"""Read-only independent audit of central 90% closed-interval coverages.

Usage: python -B check_calibration.py
No quantile inversion, no randomised PIT, no imports from the forecasting code.
"""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter, defaultdict
from statistics import median
from math import isfinite
import csv
import hashlib
import json
import os

for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import numpy as np
import pandas as pd
from scipy.special import betainc,betaincc

D=Path(__file__).resolve().parent
T=D/"tables"
if not __debug__:
    raise RuntimeError("Run without -O")


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as fh:
        yield from csv.DictReader(fh)


def measured():
    archive=D/"inputs.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest()=="4c9c76e5b8177f91d52486579d2e271cabe73dcb868e34e6f6ed5c6fd50eb9e7"
    ids=[r["serie"] for r in read(D/"series_info.csv")]
    assert len(set(ids))==len(ids)==45
    out={}
    with ZipFile(archive) as z:
        meta=pd.read_csv(z.open("sample_info.csv")).rename(columns={"replicate.id":"replicate"})
        for group in sorted({i[:2] for i in ids}):
            tab=pd.read_csv(z.open("abundance_"+group+".csv"),float_precision="round_trip")
            this=meta.loc[meta.treat2==group,["replicate","time","missing"]]
            vals=tab.merge(this,on=["replicate","time"],validate="one_to_one").sort_values(["replicate","time"])
            assert np.array_equal(vals.replicate,np.repeat(np.arange(1,9),110))
            assert np.array_equal(vals.time,np.tile(np.arange(1,111),8))
            for s in ids:
                if s[:2]!=group:
                    continue
                out[s]=vals[s[3:]].where(vals.missing=="N").to_numpy().reshape(8,110)
    return out


def active(directory):
    # Recover both strategies, breaking cross-family ties in favour of B.
    free=[]
    unrestricted=[]
    for row in read(directory/"validation.csv"):
        if row["family"] in ("B","Z"):
            value=float(row["CRPS"])
            assert isfinite(value)
            record=(value,row["family"])
            unrestricted.append(record)
            if float(row["lam"])==0:
                free.append(record)
    assert set(x[1] for x in free)=={"B","Z"}
    return min(free)[1]+"_TS",min(unrestricted)[1]+"_ANCHOR"


def tails(y,p,mean,precision):
    # For y=0, F(y-)=0 and F(y)=p. Positive observations use the beta component.
    a=mean*precision
    b=(1-mean)*precision
    assert np.all((a>0)&(b>0)&(p>=0)&(p<=1))
    assert np.isfinite(np.stack([a,b,p])).all()
    lo=p+(1-p)*betainc(a,b,y)
    hi=np.where(y==0,1.,(1-p)*betaincc(a,b,y))
    assert np.all(np.isfinite(lo+hi))
    return lo,hi


def main():
    data=measured()
    merged={}
    for x in read(D/"micro"/"test.csv"):
        if int(x["k"])!=7:
            assert not x["cover"] and not x["SELECT"]
            continue
        key=x["serie"],int(x["fold"]),int(x["h"]),int(x["day"])
        assert key not in merged and x["cover"] in ("True","False")
        assert int(x["rep"])==key[1]+1
        merged[key]=(float(x["y"]),x["cover"]=="True")
    policies={}
    outcomes={}
    for x in read(T/"unpenalised.csv"):
        k=x["serie"],int(x["fold"]),int(x["h"])
        policies.setdefault(k,x["model"])
        assert policies[k]==x["model"] and int(x["k"])==7
        day=int(x["day"])
        assert k+(day,) not in outcomes and int(x["rep"])==k[1]+1
        outcomes[k+(day,)]=float(x["y"])
    groups=defaultdict(Counter)
    detail=defaultdict(Counter)
    audits=Counter()
    min_margin=1.
    for row in read(D/"folds.csv"):
        if int(row["k"])!=7 or int(row["ncand"])==0 or int(row["test"])==0:
            continue
        s,f,h=row["serie"],int(row["fold"]),int(row["h"])
        d=D/"micro"/f"{s}_{f}_{h}_7"
        family,selected=active(d)
        assert family==policies.pop((s,f,h))
        # Reconstruct only measured origins eligible for BOTH finalists.
        v=data[s][f]
        t=np.arange(1,110-h,2)
        lagsets=((int(row["E"]),int(row["tau"])),(int(row["E2"]),int(row["tau2"])))
        offsets={i*lag for n,lag in lagsets for i in range(n)}
        t=t[t>=max(offsets)]
        t=t[np.isfinite(v[t+h])&np.isfinite(v[t[:,None]-np.array(sorted(offsets))]).all(axis=1)]
        y=v[t+h]
        assert len(t)==int(row["test"]) and np.all((y>=0)&(y<=1))
        assert np.array_equal(y,[outcomes.pop((s,f,h,day+1)) for day in t])
        # Compare row order to the original archive before pairing the laws.
        stored=list(read(d/"test.csv"))
        assert [int(r["day"]) for r in stored]==list(t+1)
        assert [float(r["y"]) for r in stored]==list(y)
        assert all(int(r["rep"])==f+1 for r in stored)
        assert all(r["cover"] in ("True","False") for r in stored)
        by_fold=np.array([r["cover"]=="True" for r in stored])
        pooled=[merged.pop((s,f,h,day+1)) for day in t]
        assert np.array_equal(y,[obs for obs,cover in pooled])
        assert np.array_equal(by_fold,[cover for obs,cover in pooled])
        audits["folds"]+=1
        audits["origins"]+=len(t)
        audits["measured zeros"]+=int(sum(y==0))
        audits["measured ones"]+=int(sum(y==1))
        with np.load(d/"forecast.npz",allow_pickle=False) as z:
            for name,code in [("FREE",family),("J","Z_TS"),("Jr","ZM_TS"),("SELECT","SELECT")]:
                p,mu,phi=[z[code+"_"+k] for k in ("p","mu","phi")]
                assert p.shape==mu.shape==phi.shape==y.shape
                if name=="SELECT":
                    assert all(np.array_equal(z[selected+"_"+k],a)
                               for k,a in zip(("p","mu","phi"),(p,mu,phi)))
                left,right=tails(y,p,mu,phi)
                covered=(left>=.05)&(right>=.05)
                assert np.array_equal(covered[y==0],p[y==0]>=.05)
                assert not covered[y==1].any()
                if name=="SELECT":
                    assert np.array_equal(covered,by_fold), (d,np.where(covered!=by_fold)[0])
                assert not np.any((left<.05)&(right<.05))
                margin=min(np.min(abs(left-.05)),np.min(abs(right-.05)))
                min_margin=min(min_margin,float(margin))
                stats=dict(n=len(y),cover=int(covered.sum()),zeros=int(sum(y==0)),ones=int(sum(y==1)),
                           covered_zeros=int(sum(covered&(y==0))),
                           point_zero=int(sum((y==0)&(p>=.95))),
                           missed_by_using_Fy_twice=int(sum((y==0)&(p>.95))),
                           below=int(sum(left<.05)),above=int(sum(right<.05)))
                groups[name,h,s].update(stats)
                detail[name,h].update(stats)
                audits["forecast rows"]+=len(y)
    assert not outcomes and not policies and not merged
    ref={}
    mismatches=[]
    maximum=0.
    for row in read(T/"cover_free.csv"):
        k=(row["model"],int(row["h"]),row["serie"])
        assert k not in ref
        rec=groups[k]
        assert rec["n"]==int(row["n"]) and rec["n"]>0
        ref[k]=100*rec["cover"]/rec["n"]
        delta=abs(ref[k]-float(row["pct"]))
        if rec["cover"]!=int(row["cover"]) or not delta<1.e-12:
            mismatches.append((k,int(row["cover"]),rec["cover"],rec["n"]))
        maximum=max(maximum,delta)
    assert set(ref)=={(label,h,s) for label in ("FREE","J","Jr") for h in (1,3,7) for s in data}
    selected_pct={}
    for row in read(T/"coverage.csv"):
        h=int(row["h"])
        assert h not in selected_pct
        all_series=[]
        for s in data:
            k=("SELECT",h,s)
            rec=groups[k]
            ref[k]=100*rec["cover"]/rec["n"]
            all_series.append(ref[k])
        summary=detail["SELECT",h]
        assert summary["n"]==int(row["n"])
        # With 45 series the quartiles and median are exact order statistics.
        ordered=sorted(all_series)
        expected=[ordered[i] for i in (11,22,33)]+[100*summary["cover"]/summary["n"]]
        actual=[float(row[key]) for key in ("q1","med","q3","mean")]
        assert np.allclose(expected,actual,rtol=0,atol=1.e-12),(expected,actual)
        selected_pct[h]=ordered[22]
        print("SELECT h, Q1, median, Q3, pooled",h,*expected)
    assert set(selected_pct)=={1,3,7}
    assert (all(85<=selected_pct[h]<=95 for h in (1,3))
            ==json.loads((T/"hypotheses.json").read_text(encoding="utf-8"))["H5"])
    assert set(ref)==set(groups)
    print("model,h,median_by_series,pooled,covered,n,zeros,covered_zeros,point_zero,missed_by_using_Fy_twice,ones,below,above")
    for (label,h),s in sorted(detail.items()):
        med=median([value for (code,days,series),value in ref.items() if code==label and days==h])
        print(label,h,med,100*s["cover"]/s["n"],
              *(s[key] for key in ("cover","n","zeros","covered_zeros","point_zero",
                                    "missed_by_using_Fy_twice","ones","below","above")),sep=",")
    print(dict(audits),"groups",len(groups),"max pct difference",maximum,"min tail boundary distance",min_margin)
    for row in mismatches:
        print("Mismatch (key, CSV cover, CDF cover, n)",row)
    assert not mismatches, len(mismatches)
    print("OK")


if __name__=="__main__":
    main()

