"""Independent, read-only audit of measured comparator forecasts.

Run python -B check_comparadores.py --horizons 1
After complete runs add 3 and 7. No imports from the experimental code.
"""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter,defaultdict
import os, sys, json, hashlib, argparse
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import ndtr,logit,expit,softmax,gammaln,betaincc
from scipy.spatial.distance import pdist
from scipy.linalg import lstsq

if not __debug__:
    raise RuntimeError("Assertions required")
D=Path(__file__).resolve().parent
C=D/"comparadores"
RES=C/"results"
SERIES=pd.read_csv(D/"series_info.csv").serie.tolist()
N=Counter()
ERR=defaultdict(float)


def match(name,a,b,tol=0.):
    aa,bb=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float))
    er=float(np.max(np.abs(aa-bb)))
    if not np.isfinite(er) or er>tol:
        raise AssertionError((name,er,tol,np.unravel_index(np.argmax(np.abs(aa-bb)),aa.shape)))
    N[name]+=aa.size
    ERR[name]=max(er,ERR[name])


def link(y):
    return logit(np.clip(y,1.e-5,1-1.e-5))


def gamma_score(y,eta,rho,p):
    precision=np.exp(rho)
    m=expit(eta)
    a,b=m*precision,expit(-eta)*precision
    interior=(a>0)&(b>0)
    aa,bb=np.where(interior,a,1.),np.where(interior,b,1.)
    d=y-m+2*(m*betaincc(aa+1,bb,y)-y*betaincc(aa,bb,y))
    half=np.exp(gammaln(aa+.5)-gammaln(aa)+gammaln(bb+.5)-gammaln(bb)
                +gammaln(precision)-gammaln(precision+.5))/precision/np.sqrt(np.pi)
    return p*y+(1-p)*(np.where(interior,d,np.abs(y-m))-p*m-(1-p)*np.where(interior,half,0.))


def cdf_score(y,loc,sd,use_logit):
    # Work directly on the observation scale, distinct from quantile integration.
    if sd==0:
        return abs(y-(expit(loc) if use_logit else np.clip(loc,0.,1.)))
    assert sd>0
    pts=loc+sd*np.array([-10.,-5.,-2.,0.,2.,5.,10.])
    if use_logit:
        pts=expit(pts)
    knots=np.unique(np.clip(np.r_[0.,1.,y,pts,1e-12,1e-8,1e-4,1-1e-4,1-1e-8,1-1e-12],0,1))
    def f(x):
        z=logit(x) if use_logit else x
        return (ndtr((z-loc)/sd)-int(x>=y))**2
    return sum(quad(f,u,v,epsabs=5.e-13,epsrel=5.e-12,limit=120)[0]
               for u,v in zip(knots[:-1],knots[1:]))


def empirical(y,x,iid=False):
    x=np.asarray(x)
    n=x.size
    # pdist counts each unordered pair once. No sorting shortcut.
    return np.mean(np.abs(x-y))-pdist(x[:,None],metric="cityblock").sum()/(n*(n-int(iid)))


def tabulate(group):
    with ZipFile(D/"inputs.zip") as z:
        raw=pd.read_csv(z.open(f"abundance_{group}.csv"),float_precision="round_trip")
        qc=pd.read_csv(z.open("sample_info.csv")).query("treat2==@group")
    qc=qc.rename(columns={"replicate.id":"replicate"})
    assert len(qc)==len(raw)==880
    frame=raw.merge(qc[["replicate","time","missing"]],on=["replicate","time"],validate="one_to_one")
    frame=frame.sort_values(["replicate","time"]).reset_index(drop=True)
    assert np.array_equal(frame.time,np.tile(np.arange(1,111),8))
    assert np.array_equal(frame.replicate,np.repeat(np.arange(1,9),110))
    tab=frame.filter(regex="^X_").astype(float)
    tab.loc[frame.missing!="N"]=np.nan
    return tab


def rebuild(data,cfg):
    # Independently reconstruct all rows in four partitions from both finalists.
    y=data[cfg.serie[3:]].to_numpy()
    test=cfg.fold
    validation=(test+1)%8
    ids=[[] for _ in range(4)]
    for r in range(8):
        for t in range(110-cfg.h):
            if not np.isfinite(y[r*110+t+cfg.h]):
                continue
            if any((t-i*d<0 or not np.isfinite(y[r*110+t-i*d]))
                   for e,d in [(cfg.E,cfg.tau),(cfg.E2,cfg.tau2)] for i in range(int(e))):
                continue
            for j,flag in enumerate([r not in (test,validation),r==validation and t%2==1,
                                      r!=test,r==test and t%2==1]):
                if flag:
                    ids[j].append(r*110+t)
    return [np.array(v,int) for v in ids]


def clv(data,cfg,idx,phase,pen):
    # Build consecutive training transitions without imputing even temporary rows.
    excluded={cfg.fold}
    if phase=="validation":
        excluded.add((cfg.fold+1)%8)
    ok=np.all(np.isfinite(data.to_numpy()),axis=1)
    allowed=ok&~np.isin(np.arange(880)//110,list(excluded))
    summary=data.loc[allowed]
    means=summary.mean()
    valid=means[(summary==0).mean()<=.70]
    selected=valid.sort_values(ascending=False,kind="stable").index[:10].tolist()
    for s in SERIES:
        if s[:2]==cfg.serie[:2] and s[3:] not in selected:
            selected.append(s[3:])
    target=selected.index(cfg.serie[3:])
    x=data[selected].to_numpy()
    tail=np.clip(1.-np.sum(x,axis=1),0.,None)
    x=np.column_stack((x,tail))
    x=x/np.sum(x,axis=1,keepdims=True)
    x=(x+.001)/(1.+.001*x.shape[1])
    transitions=np.array([t for t in range(879) if t%110<109 and allowed[t] and allowed[t+1]])
    assert np.isfinite(x[np.r_[idx,transitions,transitions+1]]).all()
    component=selected+["rest"]
    base=int(np.argmin(np.var(np.log(x[transitions+1])-np.log(x[transitions]),axis=0)))
    nonbase=np.delete(np.arange(x.shape[1]),base)
    alr=np.log(x[:,nonbase]/x[:,base:base+1])
    a=np.column_stack((np.ones(len(transitions)),x[transitions][:,nonbase]))
    b=alr[transitions+1]-alr[transitions]
    # Fit using augmented least squares instead of solving normal equations.
    ridge=np.full(x.shape[1],float(pen));ridge[0]=0.
    ext=np.diag(np.sqrt(ridge+1.e-10))
    co=lstsq(np.vstack((a,ext)),np.vstack((b,np.zeros((len(ridge),b.shape[1])))),
             lapack_driver="gelsy")[0]
    error=b-a@co
    error-=error.mean(axis=0)
    cov=error.T@error/(len(error)-1)
    scale=np.linalg.cholesky(.9*cov+np.diag(.1*cov.diagonal()+1.e-10))
    rng=np.random.default_rng([18122026,SERIES.index(cfg.serie),cfg.fold,cfg.h,7,int(phase=="validation")])
    draws=[]
    for row in idx:
        work=np.broadcast_to(alr[row],(400,len(nonbase))).copy()
        for _ in range(cfg.h):
            simplex=softmax(np.insert(work,base,0.,axis=1),axis=1)
            work+=co[0]+simplex[:,nonbase]@co[1:]+rng.normal(size=work.shape)@scale.T
        out=softmax(np.insert(work,base,0.,axis=1),axis=1)[:,target]
        draws.append(np.clip(out*(1+.001*len(component))-.001,0,1))
    return np.asarray(draws),component,component[base],len(transitions)

def audit(config,data):
    tag=(config.serie,config.fold,config.h,config.k,int(config.E),int(config.tau))
    series,fold,h,k,e,tau=tag
    path=RES/"folds"/("_".join(map(str,tag))+".npz")
    if not path.is_file():
        raise FileNotFoundError(path)
    ids=rebuild(data,config)
    train,valid,refit,test=ids
    assert [len(v) for v in ids]==[config.train,config.val,config.refit,config.test]
    signature=hashlib.sha256(repr(tag).encode()+b".".join(v.astype("<i8").tobytes() for v in ids)).hexdigest()
    raw=data[series[3:]].to_numpy()
    with np.load(path,allow_pickle=False) as f:
        assert str(f["signature"])==signature and np.isfinite(f["losses"]).all()
        info=json.loads(str(f["info"]))
        assert info["tag"]==list(tag) and info["sizes"]==list(map(len,ids))
        match("test days",f["day"],test%110+1)
        match("test replicate",f["rep"],test//110+1)
        match("measured y",f["y"],raw[test+h])
        match("validation y",f["vy"],raw[valid+h])
        match("validation days",f["vday"],valid%110+1)
        assert f["val_losses"].shape==(len(f["val_keys"]),len(valid))
        val=dict(zip(f["val_keys"].astype(str),f["val_losses"]))
        assert np.isfinite(f["val_losses"]).all()
        chosen=info["choices"]
        for m in ("SMAP","CLV","GP","GPT","GBM"):
            vals=[(np.mean(s),name.split("|")[1]) for name,s in val.items() if name.startswith(m+"|")]
            key={"SMAP":"theta","CLV":"ridge"}.get(m,m)
            if m in ("SMAP","CLV"):
                assert min((score,float(opt)) for score,opt in vals)[1]==chosen[key]
            else:
                assert min(vals,key=lambda x:x[0])[1]==chosen[key]
            N["validation choices"]+=1
        loss=dict(zip(f["methods"].astype(str),f["losses"]))
        assert set(loss)==set("PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM".split())
        y=raw[test+h]
        assert f["clv_draws"].shape==(len(y),400)
        # LN-AR uses unpenalised least squares on logit lags, with an intercept.
        z=link(raw)
        X=z[refit[:,None]-tau*np.arange(e)]
        Qry=z[test[:,None]-tau*np.arange(e)]
        b=lstsq(np.column_stack((np.ones(len(X)),X)),z[refit+h],lapack_driver="gelsy")[0]
        match("LN-AR prediction",f["LNAR_m"],b[0]+Qry@b[1:],1.e-8)
        sigma=max(1.e-6,np.sqrt(np.sum((z[refit+h]-b[0]-X@b[1:])**2)/(len(X)-e-1)))
        match("LN-AR sd",f["LNAR_sd"],sigma,1.e-9)
        for meth in ("LNAR","GP","GPT","GBM","SMAP","SMAPLIN"):
            on_link=(meth=="LNAR" or chosen.get(meth)=="logit")
            loc=f[meth+"_m"]
            scale=np.broadcast_to(f[meth+"_sd"],len(y))
            s=[cdf_score(a,b,d,on_link) for a,b,d in zip(y,loc,scale)]
            match(meth+" integral",s,loss[meth],5.e-9)
            if on_link:
                N["logit integral "+meth]+=len(y)
        for meth in ("BAR","ZIBAR"):
            score=gamma_score(y,*[f[meth+"_"+block] for block in ("eta","rho","p")])
            match(meth+" CRPS",score,loss[meth],5.e-8)
        pers=[empirical(a,expit(z[i]+z[refit+h]-z[refit])) for i,a in zip(test,y)]
        match("PERS",pers,loss["PERS"],1.e-12)
        clim=[]
        for i,a in zip(test,y):
            diff=np.abs(refit%110-i%110)
            idx=refit[diff<=max(2,diff.min())]
            clim.append(empirical(a,raw[idx+h]))
        match("CLIM",clim,loss["CLIM"],1.e-12)
        cl=[empirical(a,draw,True) for a,draw in zip(y,f["clv_draws"])]
        match("CLV U-statistic",cl,loss["CLV"],1.e-12)
        for phase,idx in (("validation",valid),("test",test)):
            for penalty in ([.1,1.,10.,100.] if phase=="validation" else [chosen["ridge"]]):
                draws,components,denominator,nt=clv(data,config,idx,phase,penalty)
                assert info[phase]["components"]==components
                assert info[phase]["denominator"]==denominator
                assert info[phase]["transitions"]==nt
                if phase=="test":
                    match("CLV simulated target",f["clv_draws"],draws,2.e-9)
                else:
                    score=[empirical(a,draw,True) for a,draw in zip(raw[idx+h],draws)]
                    match("CLV validation CRPS",val[f"CLV|{penalty}"],score,2.e-9)
    N["folds"]+=1
    print(path.name,"OK",flush=True)


def run(horizons):
    cfgs=pd.read_csv(D/"folds.csv")
    versions=json.loads((RES/"versions.json").read_text())
    for file in (C/"bench.py",C/"scores.py",D/"inputs.zip",D/"series_info.csv"):
        assert hashlib.sha256(file.read_bytes()).hexdigest()==versions[file.name]
    for group in ("SA","SB","SC","WA","WB","WC"):
        table=tabulate(group)
        for h in horizons:
            # First eligible series in each group, folds 0 and 3, ordered by series name.
            for fold in (0,3):
                pool=cfgs[(cfgs.k==7)&(cfgs.fold==fold)&(cfgs.h==h)&(cfgs.test>0)&(cfgs.ncand>0)]
                opts=pool[pool.serie.str.startswith(group)].sort_values("serie")
                audit(next(opts.itertuples(index=False)),table)
    for name in sorted(N):
        print(name,N[name],f"{ERR[name]:.12g}" if name in ERR else "")
    print("OK")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--horizons",nargs="+",choices=[1,3,7],type=int,default=[1])
    run(ap.parse_args().horizons)

