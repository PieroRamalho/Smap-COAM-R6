"""Recompute H1-H5 from the origin files, preserving the original thresholds.

Secondary sensitivity: a conditional signed-rank randomization distribution
using midranks, omitting exact zeros. This does not replace the protocol's
historical SciPy implementation.
"""
from audit_engine import *
from scipy.stats import t as student, wilcoxon, rankdata
import csv

KEYS=["serie","fold","h","k","rep","day"]
REFS="PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM".split()


def signed(x):
    x=np.asarray(x)
    x=x[x!=0.]
    if not len(x):
        return 1.
    r=np.rint(2*rankdata(abs(x))).astype(int)
    obs=int(np.sum(r[x>0]))
    counts=np.zeros(r.sum()+1,dtype=np.int64)
    counts[0]=1
    for j in r:
        counts[j:]+=counts[:-j].copy()
    assert counts.sum()==2**len(x)
    return min(1.,2.*float(min(counts[:obs+1].sum(),counts[obs:].sum()))/(2**len(x)))


def dm(v,h):
    arr=v.to_numpy()
    n=len(arr)
    if n<8 or arr.max()==arr.min():
        return np.nan
    mean=arr.mean()
    z=(v-mean).to_dict()
    order=int(np.ceil(h/2.))-1
    var=arr.var()
    for j in range(1,order+1):
        gamma=sum(u*z.get((r,t-2*j),0.) for (r,t),u in z.items())/n
        var+=2*(1-j/(order+1))*gamma
    if var<=0:
        return np.nan
    correction=(n-order)*(n-order-1)/n**2
    t=mean*np.sqrt(n*correction/var)
    return float(2*student.sf(abs(t),n-1))


def check(comparisons=True):
    panel=raw_inputs()
    zeros={s:float((y==0).sum()/np.isfinite(y).sum()) for s,y in panel.items()}
    sets=pd.read_csv(SRC/"series_info.csv").set_index("serie").conjunto.to_dict()
    test=pd.read_csv(SRC/"micro/test.csv",float_precision="round_trip")
    assert not test.duplicated(KEYS).any()
    large=test[test.k==7].copy()
    small=test[test.k==3].copy()
    if comparisons:
        comp=pd.read_csv(DIR/"results/scores.csv",float_precision="round_trip")
        joined=large.merge(comp[KEYS+["y"]+REFS],on=KEYS,how="outer",validate="one_to_one",indicator=True)
        assert joined._merge.eq("both").all()
        np.testing.assert_array_equal(joined.y_x,joined.y_y)
        large=joined
    rows=[]
    def pair(da,h,a,b,condition,panel_type):
        sel=da[(da.h==h)&da.serie.map(condition)].sort_values(["serie","rep","day"])
        gains = {}
        hits=0
        for name,d in sel.groupby("serie"):
            d=d.set_index(["rep","day"])
            xy=d[[a,b]]
            assert np.isfinite(xy.to_numpy()).all()
            ma,mb=xy.mean(axis=0).to_list()
            assert mb>0.
            gains[name]=100*(ma/mb-1.)
            p=dm(d[a]-d[b],h)
            hits+=int(gains[name]<0 and p<.05)
        data=np.array(list(gains.values()))
        stats=dict(tag=panel_type,h=h,k=int(sel.k.iloc[0]),a=a,b=b,n=len(gains),origins=len(sel),
                   median=float(np.median(data)),dm_better=hits,negative=int((data<0.).sum()),
                   wilcoxon=float(wilcoxon(data).pvalue) if np.any(data!=0) else 1.,
                   signed_permutation=signed(data))
        rows.append(stats)
        return stats,gains
    any_s=lambda n:True
    ans={}
    one=[pair(large,h,"B_ANCHOR","B_TS",any_s,"H1a") for h in (1,3,7)]
    three,g3=pair(small,1,"B_ANCHOR","B_TS",any_s,"H1b")
    g7=one[0][1]
    ans["H1a"]=all(v["n"]==45 and v["median"]<=.5 for v,g in one)
    ans["H1b"]=three["n"]==45 and three["median"]<=-1 and three["wilcoxon"]<.05
    ans["H1c_count"]=sum(g3[k]<g7[k] for k in set(g3)&set(g7))
    ans["H1c"]=len(set(g3)&set(g7))==45 and ans["H1c_count"]>22.5
    high,_=pair(large,1,"Z_ANCHOR","B_ANCHOR",lambda n:zeros[n]>.3,"H2_high")
    low,_=pair(large,1,"Z_ANCHOR","B_ANCHOR",lambda n:zeros[n]<=.3,"H2_low")
    ans["H2"]=high["n"]+low["n"]==45 and high["median"]<=-3 and high["wilcoxon"]<.05 and abs(low["median"])<=2.
    if comparisons:
        tests=[pair(large,h,"SELECT",r,any_s,"H3")[0] for h in (1,3) for r in REFS]
        ans["H3"]=all(v["n"]==45 and v["median"]<0. and v["wilcoxon"]<.05 for v in tests)
    t,_=pair(large,1,"Z_TS","Z_TIME",any_s,"H4")
    c,_=pair(large,1,"Z_TS","Z_TIME",lambda n:sets[n]=="C","H4_C")
    ans["H4"]=t["n"]==45 and t["median"]<=-2. and t["dm_better"]>=15 and c["median"]<0.
    for h in (1,3):
        part=large[large.h==h]
        cov=part.groupby("serie").cover.mean()
        ans[f"H5_count_{h}"]=len(cov)
        ans[f"H5_median_{h}"]=float(cov.median())
    ans["H5"]=all(ans[f"H5_count_{h}"]==45 and .85<=ans[f"H5_median_{h}"]<=.95 for h in (1,3))
    print(json.dumps(ans,indent=2))
    print(pd.DataFrame(rows).to_string(index=False))
    if comparisons:
        (DIR/"audit_hyp.json").write_text(json.dumps(ans,indent=2)+"\n")
        pd.DataFrame(rows).to_csv(DIR/"audit_hyp.csv",index=False)


if __name__=="__main__":
    check("--partial" not in sys.argv)

