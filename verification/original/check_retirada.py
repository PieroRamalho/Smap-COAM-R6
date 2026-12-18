"""Independent replay of validation choices and penalty-removal tables (read only).

python -B check_retirada.py
python -B check_retirada.py --stress
The default uses standard numerical libraries and stored validation finalists.
The optional stress test calls the likelihood kernel for a small replay,
with no access to any measured value on the withheld trajectory.
"""
import os
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"
import argparse
import csv
from pathlib import Path
from math import isfinite,fsum,ceil
from collections import defaultdict,Counter
from statistics import median
import numpy as np
from scipy.stats import wilcoxon

D=Path(__file__).resolve().parent
M=D/"micro"
OUT=D/"tables"
FAMILIES=("B","Z","ZM")
COUNTS=Counter()
ERR=defaultdict(float)
if not __debug__:
    raise RuntimeError("Run without -O")


def rows(path):
    with path.open("r",encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)


def check(name,x,y,tol=0.):
    err=abs(x-y)
    if not isfinite(err) or err>tol:
        raise AssertionError((name,x,y,err))
    ERR[name]=max(ERR[name],err)


def key(x):
    return x["serie"],int(x["fold"]),int(x["h"]),int(x["k"])


def candidate(x,loss="CRPS"):
    return tuple(float(x[c]) for c in (loss,"E","tau","theta","H","lam"))


def all_choices():
    # No test scores, outcomes, support diagnostics or convergence flags here.
    folds={key(x):x for x in rows(D/"folds.csv")
           if int(x["k"])==7 and int(x["test"])>0 and int(x["ncand"])>0}
    planned={}
    for k,f in folds.items():
        path=M/"_".join(map(str,k))
        assert (path/"ok").exists()
        candidates=defaultdict(list)
        top={(float(f["E"]),float(f["tau"])),(float(f["E2"]),float(f["tau2"]))}
        for line in rows(path/"validation.csv"):
            v=candidate(line)
            assert all(isfinite(z) for z in v) and v[1:3] in top and v[5] in (0.,25.)
            candidates[line["family"]].append(v)
            COUNTS["positive finalists" if v[5] else "zero finalists"]+=1
        assert set(candidates)==set(FAMILIES)
        plan={}
        for family,grid in candidates.items():
            assert len(grid)==len({z[1:] for z in grid})
            assert {z[1:3] for z in grid if z[5]==0.}==top
            zero=[z for z in grid if z[5]==0.]
            assert all(z[4] in (0.,10.) and 0<=z[3]<=10 for z in grid)
            # Key tuple orders ties exactly: CRPS, E, tau, theta, H, lambda.
            plan[family+"_TS"]=min(zero)
            plan[family+"_GLOBAL"]=min(z for z in zero if z[3]==z[4]==0.)
            plan[family+"_LOCAL"]=min(z for z in zero if z[4]==0.)
            plan[family+"_TIME"]=min(z for z in zero if z[3]==0.)
            plan[family+"_ANCHOR"]=min(grid)
            assert plan[family+"_ANCHOR"][0]<=plan[family+"_TS"][0]
            if plan[family+"_ANCHOR"][5]==0:
                assert plan[family+"_ANCHOR"]==plan[family+"_TS"]
            for pair in top:
                assert sum(z[1:3]==pair and z[5]>0 for z in grid)==1
        for name,mode in (("FREE","TS"),("SELECT","ANCHOR")):
            b,z="B_"+mode,"Z_"+mode
            if plan[b][0]==plan[z][0]:
                COUNTS[name+" family ties"]+=1
            plan[name]=b if plan[b][0]<=plan[z][0] else z
        assert plan[plan["FREE"]][5]==0
        planned[k]=plan
    COUNTS["folds"]=len(planned)
    return folds,planned


def stress(folds,planned):
    # New selector for the documented zero-penalty procedure. Use the project's
    # Fit only as the computational likelihood kernel (no study.py/removal.py).
    from engine import data,mask,partition,Fit,candidates
    from scipy.optimize import minimize_scalar
    grid=[i/10 for i in range(21)]+[2.5,3.,4.,5.,6.,8.,10.]
    for h in (1,3,7):
        k=min(key for key in folds if key[2]==h)
        serie,fold,_,nref=k
        f=folds[k]
        y=data()[serie].copy()
        y[fold,:]=np.nan
        parts=partition(y,fold,nref)
        top,common,*_=candidates(y,h,parts,[1,2,3,5,7])
        assert set(top)=={(int(f["E"]),int(f["tau"])),(int(f["E2"]),int(f["tau2"]))}
        train,valid=(common&q for q in parts[:2])
        assert not (train|valid)[fold].any()
        log=list(rows(M/"_".join(map(str,k))/"validation.csv"))
        for family in FAMILIES:
            verified={}
            def score(e,tau,t,H):
                p=e,tau,float(t),H,0.
                if p not in verified:
                    verified[p]=float(fit[e,tau].predict(t,H,0.)["loss"].mean())
                return verified[p]
            fit={}
            for e,tau in top:
                obj=Fit(y,h,e,tau,train,valid,family!="B",family=="ZM")
                fit[e,tau]=obj
                score(e,tau,0.,0.)
                # Evaluate one step for each non-global grid point separately.
                costs={(t,H):float(obj.predict(t,H,0.,full=False)["loss"].mean())
                       for H in (0.,10.) for t in grid if t>0 or H>0}
                for options in ([a for a in costs if a[0]==0.],
                                [a for a in costs if a[1]==0.],list(costs)):
                    t,H=min(options,key=lambda a:(costs[a],a))
                    score(e,tau,t,H)
            e,tau,t,H,_=min(verified,key=lambda u:(verified[u],u))
            j=grid.index(t)
            minimize_scalar(lambda u:score(e,tau,u,H),method="bounded",
                 bounds=(grid[max(j-1,0)],grid[min(j+1,len(grid)-1)]),
                 options={"xatol":.015,"maxiter":10})
            archive={candidate(r)[1:]:float(r["CRPS"]) for r in log
                     if r["family"]==family and float(r["lam"])==0.}
            assert set(archive)==set(verified), (k,family,set(archive)^set(verified))
            for a in archive:
                check("stress validation loss",archive[a],verified[a],1.e-10)
            winner=min((v,*p) for p,v in verified.items())
            assert winner[1:]==planned[k][family+"_TS"][1:]
            COUNTS["stress finalists"]+=len(verified)
            COUNTS["stress family folds"]+=1
        print("Masked test trajectory replay",k,"OK",flush=True)


def verify_original(planned):
    final=defaultdict(dict)
    for x in rows(M/"choices.csv"):
        if int(x["k"])!=7:
            continue
        k=key(x)
        method=x["model"]
        assert method not in final[k]
        label=planned[k]["SELECT"] if method=="SELECT" else method
        if method=="SELECT":
            assert x["family"]==label.split("_")[0]
        assert candidate(x,"val")==planned[k][label],(k,label,method)
        final[k][method]=x
        COUNTS["stored choices"]+=1
    assert set(final)==set(planned)
    for k in final:
        assert set(final[k])==set(planned[k])-{"FREE"}
    return final


def losses(folds,planned):
    # The complete family/parameter decision for each fold is fixed first.
    saved={}
    for x in rows(OUT/"unpenalised.csv"):
        k=key(x)
        i=k+(int(x["rep"]),int(x["day"]))
        assert i not in saved and x["model"]==planned[k]["FREE"]
        saved[i]=tuple(float(x[c]) for c in ("y","FREE","SELECT"))
    out=defaultdict(list)
    for x in rows(M/"test.csv"):
        if int(x["k"])!=7:
            continue
        k=key(x)
        i=k+(int(x["rep"]),int(x["day"]))
        assert i[4]==k[1]+1 and i[5]%2==0
        pairs={a:float(x[a]) for a in planned[k] if a not in ("SELECT","FREE")}
        for name in ("SELECT","FREE"):
            pairs[name]=pairs[planned[k][name]]
        assert float(x["SELECT"])==pairs["SELECT"]
        assert saved.pop(i)==(float(x["y"]),pairs["FREE"],pairs["SELECT"])
        assert all(isfinite(v) for v in pairs.values())
        out[k].append((i,pairs))
        COUNTS["test origins"]+=1
    assert not saved and set(out)==set(planned)
    for k in out:
        assert len(out[k])==int(folds[k]["test"])
    return out


def pct(a,b):
    return 100*(fsum(a)/fsum(b)-1)


def signed(rel):
    return float(wilcoxon(rel,alternative="two-sided").pvalue) if any(rel) else 1.


def summary(planned,final,out):
    expected={(x["first"],x["second"],int(x["h"]),x["stratum"]):x for x in rows(OUT/"removal.csv")}
    for a,b in (("SELECT","FREE"),("Z_ANCHOR","Z_TS"),("B_ANCHOR","B_TS"),("ZM_ANCHOR","ZM_TS")):
        for h in (1,3,7):
            pool=[k for k in planned if k[2]==h]
            controls={k:final[k][planned[k][b] if b=="FREE" else b] for k in pool}
            ratio={k:float(v["m"])/(int(v["E"])+2+int(b=="ZM_TS")) for k,v in controls.items()}
            cut=np.percentile(list(ratio.values()),25)
            strata={"all":pool,"low":[k for k in pool if ratio[k]<=cut],
                    "E5":[k for k in pool if int(controls[k]["E"])>=5]}
            for grp,keys in strata.items():
                if not keys:
                    continue
                ref=expected.pop((a,b,h,grp))
                series=defaultdict(list)
                full=[]
                used=0
                for k in keys:
                    flag=float(final[k][a]["lam"])>0
                    used+=flag
                    for _,v in out[k]:
                        assert flag or v[a]==v[b]
                        series[k[0]].append((v[a],v[b]))
                        full.append((v[a],v[b]))
                rel=[pct(*zip(*v)) for v in series.values()]
                assert len(rel)==len(series)
                vals1,vals2=zip(*full)
                nt=ceil(len(full)/10)
                stat={"n":len(full),"series":len(series),"folds":len(keys),"used":used,
                      "changed":sum(x!=y for x,y in full),"pct":median(rel),"p":signed(rel),
                      "win":sum(z<0 for z in rel),"tie":rel.count(0.),"loss":sum(z>0 for z in rel),
                      "allpct":pct(vals1,vals2),"tail":pct(sorted(vals1)[-nt:],sorted(vals2)[-nt:])}
                for name,value in stat.items():
                    check(name,float(ref[name]),value,1.e-10 if name in ("p","pct","allpct","tail") else 0.)
                if grp=="all":
                    print(a,b,h,stat)
                COUNTS["removal rows"]+=1
    assert not expected

def external(out):
    path=OUT/"free_comparisons.csv"
    if not path.exists():
        print("Optional external comparisons not yet available")
        return
    totals=defaultdict(lambda:defaultdict(list))
    test={i:v for entries in out.values() for i,v in entries}
    for row in rows(D/"comparadores/results/scores.csv"):
        i=key(row)+(int(row["rep"]),int(row["day"]))
        v=test.pop(i)
        for name in "PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM Z_TS ZM_TS".split():
            value=float(row[name]) if name in row else v[name]
            totals[i[2],name][i[0]].append((v["FREE"],value))
    assert not test
    for row in rows(path):
        grouped=totals.pop((int(row["h"]),row["method"]))
        rel=[pct(*zip(*data)) for data in grouped.values()]
        for key1,x in {"n":len(rel),"wins":sum(z<0 for z in rel),
                       "ties":rel.count(0.),"pct":median(rel),"p":signed(rel)}.items():
            check("external "+key1,float(row[key1]),x,1.e-10)
        COUNTS["external rows"]+=1
    assert not totals


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--stress",action="store_true")
    opt=p.parse_args()
    config,chosen=all_choices()
    if opt.stress:
        stress(config,chosen)
    actual=verify_original(chosen)
    scored=losses(config,chosen)
    summary(chosen,actual,scored)
    external(scored)
    print("Counts",dict(COUNTS))
    print("Largest differences",dict(ERR))
    print("OK")

