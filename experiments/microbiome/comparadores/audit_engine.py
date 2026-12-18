"""Independent checks against direct formulas, not the reported score summaries.

This verifier calls the implementation under test only on the observed side of
assertions. Reference constructions never call its fitting or scoring functions.
"""
import os
for var in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[var]="1"
from pathlib import Path
from zipfile import ZipFile
import json
import hashlib
from unittest.mock import patch
from types import SimpleNamespace
import sys
import math
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import expit, logit, betaln, betainc, ndtr, polygamma
from scipy.stats import beta as beta_law

DIR = Path(__file__).resolve().parent
SRC = DIR.parent
sys.path.insert(0,str(SRC))
import design as D
import engine as A

results = {}
seed = 18122026
rng = np.random.default_rng(seed)


def raw_inputs():
    out = {}
    tags = pd.read_csv(SRC/"series_info.csv").serie
    with ZipFile(SRC/"inputs.zip") as z:
        sample = pd.read_csv(z.open("sample_info.csv"))
        for gr in tags.str[:2].unique():
            table = pd.read_csv(z.open(f"abundance_{gr}.csv"),float_precision="round_trip")
            mm = sample.loc[sample.treat2==gr,["replicate.id","time","missing"]]
            table = table.merge(mm.rename(columns={"replicate.id":"replicate"}),
                                on=["replicate","time"],validate="one_to_one")
            assert len(table)==880
            for name in [n for n in tags if n[:2]==gr]:
                Y = np.full((8,110),np.nan)
                keep = table.missing.eq("N") & np.isfinite(table[name[3:]])
                Y[table.replicate[keep]-1,table.time[keep]-1] = table[name[3:]][keep]
                out[name] = Y
    candidate = D.data()
    assert set(out)==set(candidate)
    for name,y in out.items():
        np.testing.assert_array_equal(candidate[name],y)
    results.update(series=len(out),measured=sum(int(np.isfinite(x).sum()) for x in out.values()))
    return out


def legal(y,h,e,tau):
    # Direct index windows. No rolling rows through a replicate boundary.
    w = np.zeros(y.shape,dtype=bool)
    first = (e-1)*tau
    if first+h<y.shape[1]:
        windows = np.lib.stride_tricks.sliding_window_view(y,first+h+1,axis=1)
        w[:,first:-h] = np.isfinite(windows[:,:,::tau][:,:,:e]).all(axis=2)&np.isfinite(windows[:,:,-1])
    return w


def check_manifest(panel):
    folds = pd.read_csv(SRC/"folds.csv")
    trials = pd.read_csv(SRC/"screen.csv")
    man = pd.read_csv(SRC/"manifest.csv")
    keys = ["serie","fold","h","k"]
    assert len(folds)==1800 and not folds.duplicated(keys).any()
    assert not man.duplicated(keys+["part","rep","day"]).any()
    assert not trials.duplicated(keys+["E","tau"]).any()
    seen = set()
    groups = man.groupby(keys,sort=False).indices
    cand = trials.groupby(keys,sort=False).indices
    rep,day = man.rep.to_numpy(int),man.day.to_numpy(int)
    part = man.part.to_numpy()
    checked = 0
    for row in folds.itertuples(index=False):
        series,f,h,k = row.serie,row.fold,row.h,row.k
        y = panel[series]
        key = series,f,h,k
        val = (f+1)%8
        train = set(range(8))-{f,val} if k==7 else {(f+i)%8 for i in (2,3,4)}
        refit = set(range(8))-{f} if k==7 else {(f+i)%8 for i in (1,2,3)}
        assert f not in refit and f not in train and val not in train
        reps = train,{val},refit,{f}
        labels = ("train","val","refit","test")
        def masks(ok):
            return [(ok & np.isin(np.arange(8)[:,None],list(rr)) &
                     (np.arange(110)%2==1 if name in {"test","val"} else True))
                    for name,rr in zip(labels,reps)]
        baseline = masks(legal(y,h,1,1))
        assert (row.nbase,row.vbase,row.tbase)==tuple(int(baseline[j].sum()) for j in (0,1,3))
        if not row.ncand:
            assert row.nbase<5 or row.vbase==0
            assert key not in groups and key not in cand
            continue
        points = trials.iloc[cand[key]].sort_values(["score","E","tau"])
        assert len(points)==row.ncand
        winners = points[points.finalist==1]
        first,last = winners.iloc[0],winners.iloc[-1]
        assert (row.E,row.tau,row.E2,row.tau2)==(first.E,first.tau,last.E,last.tau)
        ok = legal(y,h,int(row.E),int(row.tau))&legal(y,h,int(row.E2),int(row.tau2))
        accepted = masks(ok)
        assert all(int(a.sum())==getattr(row,n) for a,n in zip(accepted,labels))
        assert row.train>=.8*row.nbase and row.val>=.8*row.vbase
        if k==7 and row.test:
            seen.add(key)
            idx = groups[key]
            assert np.all(man.E.to_numpy()[idx]==row.E) and np.all(man.tau.to_numpy()[idx]==row.tau)
            for label,mtx in zip(labels,accepted):
                k0 = idx[part[idx]==label]
                actual = np.sort((rep[k0]-1)*110+day[k0]-1)
                np.testing.assert_array_equal(actual,np.flatnonzero(mtx))
                checked+=len(k0)
        else:
            assert key not in groups
    assert len(man)==checked and set(groups)==seen
    results.update(folds=len(folds),eligibility=int(len(seen)),manifest_rows=checked,
                   test_origins=man[man.part=="test"].groupby("h").size().to_dict())


def observed_link(a):
    return logit(np.clip(a,1e-5,1.-1e-5))


def numeric(fun,x,step=1.e-5):
    # Central, fourth order, coordinate-wise.
    return np.array([(fun(x-2*z)-8*fun(x-z)+8*fun(x+z)-fun(x+2*z))/(12*step)
                     for z in np.eye(len(x))*step])


def record(name,obs,ref,tol=1.e-9):
    x = float(np.max(np.abs(obs-ref),initial=0.))
    assert np.isfinite(x) and x<=tol,(name,x,tol)
    results[name]=max(x,results.get(name,0.))


def manual(y,h,e,tau,m,s,b,d,positive,at):
    """Direct loop in calendar time. Residuals are dated by their observed target."""
    out=[]
    for j in sorted(set(np.nonzero(at)[0])):
        R={}
        for day in range((e-1)*tau,np.flatnonzero(at[j])[-1]+1):
            if at[j,day]:
                out.append(R.get(day,0.))
            if day+h>=y.shape[1]:
                break
            obs=y[j,day+h]
            x=y[j,day-np.arange(e)*tau]
            if np.isfinite(obs) and np.isfinite(x).all() and (not positive or obs>0):
                eta=b[0]+b[1:]@((observed_link(x)-m)/s)+d*R.get(day,0.)
                R[day+h]=observed_link(obs)-eta
    return np.array(out)


def check_filter():
    count=0
    for h,e,tau in ((1,1,1),(3,4,2),(7,4,3),(1,6,3),(7,20,1)):
        y = rng.beta(2.,5.,size=(5,110))
        y[rng.random(size=y.shape)<.07]=0.
        y[rng.random(size=y.shape)<.025]=np.nan
        ok = legal(y,h,e,tau)
        np.testing.assert_array_equal(D.mask(y,h,e,tau),ok)
        train = ok & (np.arange(5)[:,None]<3)
        hold = ok & (np.arange(5)[:,None]>=3)&(np.arange(110)%2==1)
        for pos in [False,True]:
            past = A.chains(y,h,e,tau,train,hold,pos)
            for at,history in zip((train,hold),past):
                if pos and at is train:
                    filtered = np.zeros(y.shape,dtype=bool)
                    filtered[:,:-h]=y[:,h:]>0
                    at=at&filtered
                m,s = rng.normal(size=e),rng.uniform(.7,1.2,size=e)
                b = rng.uniform(-.08,.08,size=e+1)
                d = rng.choice([-.82,.01,.45,.92])
                f = A.Filter(y,h,e,tau,history,at,m,s)
                got,adj = f.residual(b,d,True)
                gold = manual(y,h,e,tau,m,s,b,d,pos,at)
                record("filter_max_abs",got,gold,2.e-12)
                assert len(got) and adj is not None
                g=rng.normal(size=len(got))
                def eval_filter(x):
                    return g@f.residual(x[:-1],x[-1])[0]
                gb,gd = adj(g)
                dn = numeric(eval_filter,np.r_[b,d])
                record("adjoint_max_scaled",np.r_[gb,gd]/(1+abs(dn)),dn/(1+abs(dn)),1.e-7)
                # Alter every later response in one replicate without changing
                # the issue-time inputs or the already selected origins.
                clone = y.copy()
                rr,tt = np.nonzero(at)
                ix=len(rr)//2
                clone[rr[ix],tt[ix]+1:] = .877
                upd = A.chains(clone,h,e,tau,train,hold,pos)
                hp = upd[1] if at is hold else upd[0]
                changed = A.Filter(clone,h,e,tau,hp,at,m,s).residual(b,d)[0]
                record("future_leakage_max",got[ix:ix+1],changed[ix:ix+1],1.e-14)
                count+=1
            if e>6:continue
            ix=tuple(np.nonzero(train))
            if pos:
                ix=tuple(n[y[ix[0],ix[1]+h]>0] for n in ix)
            at=np.zeros_like(train)
            at[ix]=True
            z=y[ix[0][:,None],ix[1][:,None]-np.arange(e)*tau]
            v=np.clip(y[ix[0],ix[1]+h],1.e-5,1-1.e-5)
            X=np.column_stack((np.ones(len(v)),(observed_link(z)-m)/s))
            f = A.Filter(y,h,e,tau,past[0],at,m,s)
            def probe(fn,start,**kwargs):
                x=np.r_[b,.32,np.log(7.)]
                val,grad=fn(x)
                def ll(th):
                    eta=X@th[:-2]+th[-2]*manual(y,h,e,tau,m,s,th[:-2],th[-2],pos,at)
                    u=expit(np.clip(eta,-20.,20.))
                    phi=np.exp(th[-1])
                    return -beta_law.logpdf(v,u*phi,(1.-u)*phi).sum()+5.e-7*(th@th)
                record("likelihood_abs",val,ll(x),1.e-8)
                dg=numeric(lambda coef:fn(coef)[0],x)
                record("global_ma_gradient_max_scaled",grad/(1+abs(dg)),dg/(1+abs(dg)),1.e-6)
                return SimpleNamespace(x=x,success=True,fun=val)
            with patch.object(A,"minimize",side_effect=probe):
                A.global_fit(X,v,f)
    results["filter_cases"]=count


def check_local():
    for _ in range(10):
        X = np.column_stack((np.ones(43),rng.normal(size=(43,5))))
        y = rng.beta(.7,2,size=len(X))
        w = rng.uniform(size=(7,len(X)))
        b = rng.normal(scale=.25,size=(len(w),X.shape[1]+1))
        b[:,-1] = rng.uniform(-1.,6.,size=len(w))
        u = np.log(y),np.log1p(-y)
        stats = A.beta_stats(X,b,u)
        J,S = A.beta_update(X,b,stats,w)
        for j,(wj,bj) in enumerate(zip(w,b)):
            def ll(x):
                mu=expit(X@x[:-1])
                phi=np.exp(x[-1])
                return wj@beta_law.logpdf(y,mu*phi,(1-mu)*phi)
            grad=numeric(ll,bj)
            record("local_gradient_max_scaled",S[j]/(1+abs(grad)),grad/(1+abs(grad)),1.e-6)
            mu=expit(X@bj[:-1])
            phi=np.exp(bj[-1])
            a,beta=mu*phi,(1-mu)*phi
            r=phi*mu*(1-mu)
            J1=np.column_stack((r[:,None]*X,a))
            J2=np.column_stack((-r[:,None]*X,beta))
            J3=J1+J2
            expected=(J1.T*(wj*polygamma(1,a)))@J1+(J2.T*(wj*polygamma(1,beta)))@J2
            expected-=(J3.T*(wj*polygamma(1,phi)))@J3
            record("fisher_max_abs",J[j],expected,1.e-8)
    # Information-score identity at the interior fixed effects.
    mu=expit(np.linspace(-10,10,341))
    for lp in (-2.,2.,6.,16.):
        got=np.array(A.info(logit(mu),lp))
        x=mu*np.exp(lp)
        z=(1-mu)*np.exp(lp)
        r=np.exp(lp)*mu*(1-mu)
        a,b=polygamma(1,x),polygamma(1,z)
        expect=np.array([r*r*(a+b),r*(x*a-z*b),
                         x*x*a+z*z*b-np.exp(2*lp)*polygamma(1,np.exp(lp))])
        record("trigamma_max_scaled",got/(1+abs(expect)),expect/(1+abs(expect)),1.e-6)


def check_scores():
    def cdf(y,fn,breaks=()):
        cuts=sorted({0.,1.,y,*[x for x in breaks if 0<x<1]})
        return sum(quad(lambda t:(fn(t)-float(t>=y))**2,a,b,
                        epsabs=1.e-12,epsrel=1.e-11,limit=300)[0] for a,b in zip(cuts,cuts[1:]))
    for y in (0.,.012,.55,1.):
        for p in (0.,.22,.95,1.):
            for a,b in ((.13,.71),(1.,1.),(17.,19.),(3.2,55.),(300.,1000.)):
                score=D.crps(y,a/(a+b),a+b,p)
                target=cdf(y,lambda u:p+(1-p)*betainc(a,b,u),[a/(a+b)])
                record("zib_max_abs",score,target,1.e-9)
        for m,s in ((.001,.02),(-.2,.3),(.3,.01),(.99,.018),(1.3,.2)):
            score=D.censored(y,m,s)
            target=cdf(y,lambda u:ndtr((u-m)/s),[m-8*s,m,m+8*s])
            record("censored_max_abs",score,target,1.e-10)


if __name__=="__main__":
    assert __debug__
    for name in ("design.py","engine.py","manifest.csv","folds.csv","screen.csv"):
        results[name]=hashlib.sha256((SRC/name).read_bytes()).hexdigest()
    check_filter()
    check_local()
    check_scores()
    check_manifest(raw_inputs())
    print(json.dumps(results,indent=2))
    (DIR/"audit_engine.json").write_text(json.dumps(results,indent=2)+"\n")

