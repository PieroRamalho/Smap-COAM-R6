"""Verify model selections, scoring and calibration from saved transfer laws."""
from audit_engine import *
import csv
from scipy.special import gammaln,betaincinv
from collections import Counter,defaultdict


def mixture_crps(y,p,m,k):
    # Independent evaluation via the beta lower partial moment and
    # E max(X1,X2) - E X, using duplication of gamma factors.
    a,b=k*m,k*(1-m)
    first=2*(y*betainc(a,b,y)-m*betainc(1+a,b,y))+m-y
    # B(2a,2b)/B(a,b)^2 = E|X-X'| * k/4
    # Duplication identity avoids gamma overflow at high precision.
    half_gini=np.exp(gammaln(a+.5)-gammaln(a)+gammaln(b+.5)-gammaln(b)+
                     gammaln(k)-gammaln(k+.5)-.5*np.log(np.pi))/k
    return p*y+(1-p)*(first-p*m-(1-p)*half_gini)


def check_persist(folder,panel,counts,allow_sim):
    def records(name):
        with (folder/name).open(encoding="utf8",newline="") as f:
            return list(csv.DictReader(f))
    def config(row):
        return tuple(float(row[key]) for key in ("E","tau","theta","H","lam"))
    vp = records("validation.csv")
    tests = records("test.csv")
    choices = {c["model"]:c for c in records("choices.csv")}
    assert tests and vp and choices
    model_cols={k:np.array([float(t[k]) for t in tests]) for k in choices}
    series = tests[0]["serie"]
    fold,h,k = [int(tests[0][s]) for s in ("fold","h","k")]
    y=np.array([float(t["y"]) for t in tests])
    rep,day=[np.array([int(t[d])-1 for t in tests]) for d in ("rep","day")]
    if not allow_sim:
        assert (rep==fold).all()
        assert (day%2==1).all()
        np.testing.assert_array_equal(y,panel[series][rep,day+h])
    else:
        assert np.all(rep==0)
        truemu,truep,oracle=[np.array([float(t[d]) for t in tests]) for d in ("true_mu","true_p","oracle")]
        record("oracle_abs",oracle,mixture_crps(y,truep,truemu,60.),1.e-9)
    expected={}
    for rec in vp:
        family=rec["family"]
        key=config(rec)
        cfg=(float(rec["CRPS"]),key)
        assert np.isfinite(cfg[0])
        _,_,th,H,lam=key
        allowed = ["ANCHOR"]
        if not lam:
            allowed.append("TS")
            if not th:
                allowed.append("TIME")
            if not H:
                allowed.append("LOCAL")
            if not th and not H:
                allowed.append("GLOBAL")
        for md in allowed:
            id_=family+"_"+md
            if id_ not in expected or cfg<expected[id_]:
                expected[id_] = cfg
    if "SELECT" in choices:
        winner=min(["B_ANCHOR","Z_ANCHOR"],key=lambda n:expected[n][0])
        assert choices["SELECT"]["family"]==winner[0]
        expected["SELECT"]=expected[winner]
        np.testing.assert_array_equal(model_cols["SELECT"],model_cols[winner])
    assert set(expected)==set(choices)
    counts["validation_candidates"]+=len(vp)
    counts["choice_rows"]+=len(choices)
    counts["origins"]+=len(y)
    counts["folds"]+=1
    with np.load(folder/"forecast.npz",allow_pickle=False) as data:
        for model,val in expected.items():
            row=choices[model]
            assert (float(row["val"]),config(row))==val
            p,m,phi=[data[model+"_"+s] for s in ("p","mu","phi")]
            assert np.all((0<=p)&(p<=1)&(0<m)&(m<1)&(0<phi))
            s=mixture_crps(y,p,m,phi)
            record("saved_loss_abs",s,model_cols[model],2.e-8)
            counts["scored"]+=len(y)
            assert abs(np.median(data[model+"_m"])-float(row["m"]))<1.e-8
            assert data[model+"_short"].sum()==int(row["short"])
            if model=="SELECT":
                low,high,pit=[np.array([float(t[v]) for t in tests]) for v in ("lower","upper","PIT")]
                cv = np.array([t["cover"]=="True" for t in tests])
                np.testing.assert_array_equal(cv,(low<=y)&(y<=high)&(y<1))
                for target,tau in ((low,.05),(high,.95)):
                    value=np.zeros_like(y)
                    pos=p<tau
                    value[pos]=betaincinv((m*phi)[pos],((1-m)*phi)[pos],(tau-p[pos])/(1-p[pos]))
                    record("saved_quantile_abs",target,value,1.e-8)
                assert np.all((0<=pit)&(pit<=1))
                assert np.all(pit[y==0]<=p[y==0])
                f=p+(1-p)*betainc(m*phi,(1-m)*phi,y)
                record("pit_positive_abs",pit[y>0],f[y>0],1.e-10)


def run(partial):
    panel=raw_inputs()
    for name,n in (("micro",1781),("simulation",288)):
        counts=Counter()
        paths=sorted((SRC/name).glob("*/ok"))
        if not partial:
            assert len(paths)==n,(name,len(paths),n)
        for fl in paths:
            check_persist(fl.parent,panel,counts,name=="simulation")
        print(name,dict(counts),flush=True)
        results[name]=dict(counts)
    print(json.dumps(results,indent=2))
    if not partial:
        (DIR/"audit_saved.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__=="__main__":
    run("--partial" in sys.argv)

