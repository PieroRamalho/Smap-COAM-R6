"""Eleven comparators for the measured replicate-transfer experiment.

All forecast origins, fold identities and embeddings come from manifest.csv.
No forecast or historical score is loaded. Run with python -B bench.py.
"""
import os
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import argparse
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import sys
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize_scalar
from scipy.spatial.distance import cdist
from scipy.special import expit, logit
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor

import scores

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
OUT = HERE/"results"
ENGINE = HERE/"engine"
KEY = ["serie","fold","h","k","E","tau"]
M = ["PERS","CLIM","BAR","LNAR","ZIBAR","SMAP","SMAPLIN","GP","GPT","CLV","GBM"]
sys.path.insert(0, str(DATA))
from settings import CFG
from impute import series as completed_series
from design import delays
OPT = CFG["comparison"]
GRID = CFG["theta"]
RIDGE = OPT['ridge']
SEED = CFG['seed']
EPS = CFG['logit_epsilon']
NDRAW = OPT['draws']
DAY = np.tile(np.arange(1,111),8)
REP = np.repeat(np.arange(1,9),110)
META = dict(python=sys.version, scipy=scipy.__version__, sklearn=sklearn.__version__,
            numpy=np.__version__, pandas=pd.__version__, seed=SEED)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def prepare():
    """Verify the measured matrices; the five Python modules ship as source."""
    ENGINE.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    hashes = {}
    for line in (DATA/"inputs.sha256").read_text().splitlines():
        h, n = line.split()
        hashes[n] = h
    with ZipFile(DATA/"inputs.zip") as z:
        assert set(z.namelist()) == set(hashes)
        for name, checksum in hashes.items():
            assert hashlib.sha256(z.read(name)).hexdigest()==checksum, name
        for name in ("smap_anchor","piloto","e2_familias","e2_gp","e2_clv"):
            fn = ENGINE/(name+".py")
            if not fn.is_file():
                raise FileNotFoundError(fn)
    files = [DATA/"inputs.zip",DATA/"series_info.csv",Path(__file__),HERE/"scores.py"]
    return {p.name:digest(p) for p in files}


def initialize():
    global sm, gp, clv, fam, wls, RAW, TARGETS
    sys.path.insert(0,str(ENGINE))
    import smap_anchor as sm
    import e2_gp as gp
    import e2_clv as clv
    import e2_familias as fam
    from piloto import wls
    RAW = {}
    TARGETS = pd.read_csv(DATA/"series_info.csv").serie.tolist()
    assert len(set(TARGETS)) == 45
    with ZipFile(DATA/"inputs.zip") as z:
        qc = pd.read_csv(z.open("sample_info.csv"))
        for group in sorted({s[:2] for s in TARGETS}):
            raw = pd.read_csv(z.open("abundance_"+group+".csv"),float_precision="round_trip")
            raw = raw.set_index(["replicate","time"]).sort_index()
            quality = qc.loc[qc.treat2==group].set_index(["replicate.id","time"]).sort_index()
            assert quality.index.equals(raw.index)
            assert np.array_equal(raw.index.to_frame(index=False).values,np.column_stack((REP,DAY)))
            tab = raw.loc[:,raw.columns.str.startswith("X_")].copy()
            tab.loc[quality.missing.to_numpy()!="N",:] = np.nan
            RAW[group] = tab


def splits(test,k):
    assert 1<=test<=8 and k==7
    v = test%8+1
    refit = [r for r in range(1,9) if r!=test]
    return [r for r in refit if r!=v],[v],refit,[test]


def jobs_from_frame(df):
    assert not df.duplicated(KEY[:4]+["part","rep","day"]).any()
    assert not df[KEY+["part","rep","day"]].isna().any().any()
    assert set(df.part)=={"train","val","refit","test"}
    jobs = []
    for key,g in df.groupby(KEY,sort=False):
        tag = (key[0],*map(int,key[1:]))
        assert tag[0].isalnum() or tag[0].replace("_","").isalnum()
        ids = []
        for part,reps in zip(["train","val","refit","test"],splits(tag[1]+1,tag[3])):
            rows = g.loc[g.part==part]
            rep,day = rows.rep.to_numpy(int),rows.day.to_numpy(int)
            assert len(rows)>0 and np.all(np.isin(rep,reps)) and np.all((1<=day)&(day<=110))
            if part in {"val","test"}:
                assert (day%2==0).all()
            ids.append(np.sort(110*(rep-1)+day-1))
        jobs.append((tag,ids))
    return sorted(jobs, key=lambda j:(j[0][2],j[0][0],j[0][1]))


def classic(X,Q,yl,y,theta=None):
    """Uncensored least squares; censor the predictive law on [0,1]."""
    x,q = sm.design(X,Q)
    dist = cdist(Q,X)
    ratio = np.divide(dist,dist.mean(1,keepdims=True),out=np.zeros_like(dist),
                      where=dist.mean(1,keepdims=True)>0.)
    ratio -= ratio.min(1,keepdims=True)
    tried,laws = {},{}
    def evaluate(t):
        if t in tried:
            return tried[t]
        if not t:
            c,sd = wls(x,yl,np.ones(len(yl)))
            m = q@c
        else:
            W = np.exp(-2*t*ratio)
            m,sd = np.empty(len(y)),np.empty(len(y))
            for j,w in enumerate(W):
                keep = w>sm.TRUNC
                c,sd[j] = wls(x[keep],yl[keep],w[keep])
                m[j] = q[j]@c
        tried[t] = scores.censored(y,m,sd)
        laws[t] = (m,sd)
        return tried[t]
    if theta is None:
        loss = lambda t: evaluate(t).mean()
        best = min(GRID,key=loss)
        idx = GRID.index(best)
        minimize_scalar(loss,bounds=(GRID[max(0,idx-1)],GRID[min(len(GRID)-1,idx+1)]),
                        method="bounded",options={"xatol":OPT['theta_tolerance'],"maxiter":OPT['theta_refinements']})
        theta = min(tried,key=lambda t:(loss(t),t))
    s,lin = evaluate(theta),evaluate(0.)
    par = dict(SMAP_m=laws[theta][0],SMAP_sd=laws[theta][1],
               SMAPLIN_m=laws[0.][0],SMAPLIN_sd=laws[0.][1])
    return s,lin,theta,tried,par


def composition(series,reps):
    """Select the extra components using only training sample means and zeros."""
    raw = RAW[series[:2]]
    a = raw.to_numpy()
    lib = np.isin(REP,reps) & np.all(np.isfinite(a),axis=1)
    assert lib.any()
    active = np.flatnonzero((a[lib]==0).mean(axis=0)<=.70)
    j = active[np.argsort(-a[lib].mean(axis=0)[active],kind="stable")[:10]].tolist()
    for target in TARGETS:
        if target[:2] == series[:2]:
            ix = raw.columns.get_loc(target[3:])
            if ix not in j:
                j.append(ix)
    components = a[:,j]
    balance = np.maximum(0.,1.-components.sum(axis=1))
    comp = np.column_stack((components,balance))
    target = j.index(raw.columns.get_loc(series[3:]))
    return comp,target,list(raw.columns[j])+["rest"]


def clv_forecast(series,reps,idx,h,obs,seed,lam=None):
    """Daily transitions never cross a missing observation or a replicate."""
    comp,target,labels = composition(series,reps)
    lib = np.flatnonzero(np.isin(REP,reps))
    model = clv.CLV(comp,REP,DAY,lib)
    assert model.ok[idx].all() and len(model.t0)>1
    assert np.isin(REP[model.t0],reps).all() and np.isin(REP[model.t1],reps).all()
    assert np.isfinite(comp[np.r_[model.t0,model.t1,idx]]).all()
    assert np.array_equal(DAY[model.t1],DAY[model.t0]+1)
    samples = {}
    def run(pen):
        B,L = model.ajusta(pen)
        rng = np.random.default_rng(seed)
        draws = np.stack([model.simula(B,L,i,h,target,NDRAW,rng) for i in idx])
        samples[pen] = draws
        return scores.empirical(obs,draws,iid=True)
    tests = {p:run(p) for p in (RIDGE if lam is None else [lam])}
    if lam is None:
        lam = min(RIDGE,key=lambda p:tests[p].mean())
    return tests[lam],lam,dict(components=labels,denominator=labels[model.r],
                              transitions=len(model.t0)),tests,samples[lam]


def gp_fit(X,Q,yl,seed):
    model = gp.GP(X,yl,nsub=OPT['gp_subset'],seed=seed).fit()
    return model.predict(Q)


def gbm_fit(X,Q,yl,rep):
    pars = dict(max_iter=300,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=20,
                l2_regularization=1.,early_stopping=False,random_state=SEED)
    def reg(train,test):
        return HistGradientBoostingRegressor(**pars).fit(X[train],yl[train]).predict(test)
    # Estimate scale on whole held-out replicates, within the current library.
    reps = np.unique(rep)
    if len(reps)<2:
        raise ValueError("Need at least two measured library replicates")
    residuals = []
    for i in range(min(3,len(reps))):
        valid = np.isin(rep,reps[i::3])
        residuals.append(yl[valid]-reg(~valid,X[valid]))
    sd = np.std(np.concatenate(residuals))
    return reg(slice(None),Q),sd


def global_models(X,Q,train,y):
    x,q = sm.design(X,Q)
    clipped = np.clip(train,EPS,1-EPS)
    z = logit(clipped)
    offset = z.mean()
    c,scale = wls(x,z-offset,np.ones(len(x)))
    out = {"LNAR":scores.logit_normal(y,offset+q@c,scale)}
    params = dict(LNAR_m=offset+q@c,LNAR_sd=scale)
    def fit_beta(key,rows,p=0.):
        off = np.full(len(x[rows]),offset)
        with np.errstate(invalid="ignore",divide="ignore",over="ignore"):
            coef,_ = sm.global_fit("beta",x[rows],sm.Data(clipped[rows]),off)
        assert np.isfinite(coef).all()
        params[key+"_eta"] = offset+q@coef[:-1]
        params[key+"_rho"] = coef[-1]
        params[key+"_p"] = p
        return scores.beta(y,offset+q@coef[:-1],coef[-1],p)
    out["BAR"] = fit_beta("BAR",slice(None))
    pos = train>0
    fallback = pos.sum()<X.shape[1]+4
    if fallback or pos.all():
        out["ZIBAR"] = out["BAR"].copy()
        for col in ("eta","rho","p"):
            params["ZIBAR_"+col] = params["BAR_"+col]
    else:
        a,_ = fam.logistic_global(x,(~pos).astype(float))
        out["ZIBAR"] = fit_beta("ZIBAR",pos,expit(q@a))
    return out,bool(fallback),params


def fit_phase(tag,idx1,idx2,ref,choose=None):
    series,fold,h,k,e,tau = tag
    val = choose is None
    pick = {} if val else choose.copy()
    raw = RAW[series[:2]][series[3:]].to_numpy()
    past = delays(completed_series(series,fold,k)[0 if val else 1]).reshape(-1)
    lag = np.arange(e)*tau
    idx = np.r_[idx1,idx2]
    assert np.all(DAY[idx]>lag[-1]) and np.all(DAY[idx]+h<=110)
    assert np.isfinite(raw[idx]).all() and np.isfinite(past[idx[:,None]-lag]).all() and np.isfinite(raw[idx+h]).all()
    assert not np.isin(REP[idx2],ref).any()
    X,Q = past[idx1[:,None]-lag],past[idx2[:,None]-lag]
    yl,y = raw[idx1+h],raw[idx2+h]
    z = logit(np.clip(raw,EPS,1-EPS))
    zp = logit(np.clip(past,EPS,1-EPS))
    ZX,ZQ = zp[idx1[:,None]-lag],zp[idx2[:,None]-lag]
    zl = z[idx1+h]
    seed = [SEED,TARGETS.index(series),fold,h,k,int(val)]
    params, diag = {}, {}
    curve = {}
    model = {}
    if not val:
        model,diag["zib_fallback"],params = global_models(ZX,ZQ,yl,y)
        delta = zl-z[idx1]
        model["PERS"] = scores.empirical(y,expit(z[idx2,None]+delta))
        params.update(pers_delta=delta,pers_origin=z[idx2])
        dist = np.abs(DAY[idx2+h,None]-DAY[idx1+h])
        near = dist<=np.maximum(2,dist.min(axis=1,keepdims=True))
        diag["clim_extended"] = int((dist.min(axis=1)>2).sum())
        model["CLIM"] = np.array([scores.empirical(t,yl[ok]) for t,ok in zip(y,near)])
        params.update(clim_mask=near,clim_library=yl)
    smap,linear,pick["theta"],trial,law = classic(X,Q,yl,y,pick.get("theta"))
    model.update(SMAP=smap,SMAPLIN=linear)
    params.update(law)
    if val:
        curve.update({"SMAP|"+repr(float(a)):v for a,v in trial.items()})
    cl,pick["ridge"],info,trial,sample = clv_forecast(series,ref,idx2,h,y,seed,pick.get("ridge"))
    diag.update(info)
    model["CLV"] = cl
    params["clv_draws"] = sample
    if val:
        curve.update({"CLV|"+str(a):v for a,v in trial.items()})
    for method in ("GP","GPT","GBM"):
        variants = {}
        for scale in (("logit","raw") if val else (pick[method],)):
            x,q,train = (ZX,ZQ,zl) if scale=="logit" else (X,Q,yl)
            if method!="GP":
                x,q = np.column_stack((x,DAY[idx1])),np.column_stack((q,DAY[idx2]))
            if method=="GBM":
                loc,sd = gbm_fit(x,q,train,REP[idx1])
            else:
                loc,sd = gp_fit(x,q,train,seed)
            score = scores.logit_normal if scale=="logit" else scores.censored
            loss = score(y,loc,sd)
            assert np.isfinite(loss).all(), (tag, method, scale)
            variants[scale] = loss
            if val:
                curve[method+"|"+scale] = loss
            else:
                params[method+"_m"],params[method+"_sd"] = loc,sd
        pick[method] = min(variants,key=lambda name:variants[name].mean())
        model[method] = variants[pick[method]]
    for loss in list(model.values())+list(curve.values()):
        assert np.isfinite(loss).all() and loss.min()>=-1.e-7 and loss.max()<=1.000001, tag
    return model, pick, diag, curve, params


def filename(tag):
    return OUT/"folds"/("_".join(map(str,tag))+".npz")


def payload(job):
    tag,ids = job
    return hashlib.sha256(repr(tag).encode()+b".".join(x.astype("<i8").tobytes() for x in ids)).hexdigest()


def work(job):
    tag,ids = job
    fn = filename(tag)
    t0 = time.monotonic()
    if fn.exists():
        with np.load(fn,allow_pickle=False) as f:
            assert str(f["signature"])==payload(job)
        return tag,0.
    a,b,c,d = ids
    train,_,refit,_ = splits(tag[1]+1,tag[3])
    _,pick,vdiag,curve,_ = fit_phase(tag,a,b,train)
    model,chosen,tdiag,_,params = fit_phase(tag,c,d,refit,pick)
    assert chosen==pick
    series,fold,h,k,e,tau = tag
    raw = RAW[series[:2]][series[3:]].to_numpy()
    record = dict(tag=tag, choices=pick, validation=vdiag, test=tdiag,
                  sizes=list(map(len,ids)),elapsed=time.monotonic()-t0)
    with fn.with_suffix(".tmp").open("wb") as file:
        np.savez_compressed(file, signature=payload(job), info=json.dumps(record),
                            vday=DAY[b], vy=raw[b+h], day=DAY[d],rep=REP[d],y=raw[d+h],
                            losses=np.array([model[m] for m in M]),methods=M,
                            val_keys=list(curve),val_losses=np.array(list(curve.values())),
                            **params)
    fn.with_suffix(".tmp").replace(fn)
    return tag,time.monotonic()-t0


def collect(jobs):
    rows,metadata = [],[]
    for job in jobs:
        tag,ids = job
        fn = filename(tag)
        with np.load(fn,allow_pickle=False) as f:
            assert str(f["signature"])==payload(job)
            assert list(f["methods"])==M
            assert np.array_equal(f["day"],DAY[ids[-1]])
            assert np.array_equal(f["rep"],REP[ids[-1]])
            vals = f["losses"]
            assert np.isfinite(vals).all()
            group = dict(zip(KEY,tag))
            frame = pd.DataFrame({**group,"rep":f["rep"],"day":f["day"],"y":f["y"],
                                  **dict(zip(M,vals))})
            info = json.loads(str(f["info"]))
            metadata.append({**group,**info["choices"],**info["test"],
                             **dict(zip(["train","val","refit","test"],info["sizes"])),
                             "seconds":info["elapsed"]})
            rows.append(frame)
    if not rows:
        raise ValueError("No jobs")
    complete = pd.concat(rows,ignore_index=True)
    assert not complete.duplicated(["serie","fold","h","k","day"]).any()
    for name,table in (("scores",complete),("choices",pd.DataFrame(metadata))):
        tmp = OUT/(name+".tmp")
        table.to_csv(tmp,index=False)
        tmp.replace(OUT/(name+".csv"))
    print("Collected",len(jobs),"folds and",len(complete),"paired origins.",flush=True)


def main(opt):
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    global OUT
    OUT = opt.out.resolve()
    versions = {**META,**prepare()}
    meta = OUT/"versions.json"
    if meta.exists():
        if json.loads(meta.read_text())!=versions:
            raise RuntimeError("Code, data or environment changed. Choose a new --out directory.")
    else:
        meta.write_text(json.dumps(versions,indent=2))
    (OUT/"folds").mkdir(exist_ok=True)
    cases = jobs_from_frame(pd.read_csv(opt.manifest))
    if opt.only:
        cases = [j for j in cases if j[0][2] in opt.only]
    if opt.limit:
        cases = cases[:opt.limit]
    print("Requested folds",len(cases),"at",time.strftime("%Y-%m-%d %H:%M:%S"),flush=True)
    if opt.collect:
        collect(cases)
        return
    remaining = [j for j in cases if not filename(j[0]).exists()]
    t0 = time.monotonic()
    if remaining:
        with Pool(opt.workers,initializer=start,initargs=(OUT,)) as pool:
            for i,(key,seconds) in enumerate(pool.imap_unordered(work,remaining,1),1):
                if i<6 or i%12==0 or i==len(remaining):
                    elapsed = time.monotonic()-t0
                    print(i,len(remaining),key,f"job {seconds:.2f}s, elapsed {elapsed:.1f}s, "
                          f"ETA {(len(remaining)-i)*elapsed/i/60:.1f} min",flush=True)
    collect(cases)


def start(folder):
    global OUT
    OUT = folder
    initialize()


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--manifest",type=Path,default=DATA/"manifest.csv")
    parser.add_argument("--out",type=Path,default=OUT)
    parser.add_argument("--limit",type=int)
    parser.add_argument("--only",nargs="+",type=int,choices=[1,3,7])
    parser.add_argument("--collect",action="store_true")
    main(parser.parse_args())

