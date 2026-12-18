"""Independent regeneration of the two-stage screen and its validation losses."""
from audit_engine import *
from scipy.linalg import lstsq
from scipy.spatial.distance import cdist
from scipy.stats import rankdata

source = SRC/"screen.csv"


def normal(y,mu,s):
    def term(z):
        f=ndtr(z)
        return z*f**2 + f*np.sqrt(2/np.pi)*np.exp(-z**2/2) - ndtr(z*np.sqrt(2))/np.sqrt(np.pi)
    return s*(term((y-mu)/s)-term(-mu/s)+term((mu-y)/s)-term((mu-1)/s))


def regression(y,h,e,tau,good,train,val):
    def get(which):
        r,t=np.where(good&which)
        return y[r[:,None],t[:,None]-np.arange(e)*tau],y[r,t+h]
    x,v=get(train)
    p,q=get(val)
    xm=x.mean(0)
    dev=x.std(0)+1.e-12
    X=np.column_stack((np.ones(len(x)),(x-xm)/dev))
    P=np.column_stack((np.ones(len(p)),(p-xm)/dev))
    # SVD solution in an independent LAPACK wrapper
    b=lstsq(X,v,cond=max(X.shape)*np.finfo(float).eps,lapack_driver="gelss")[0]
    s=max(np.sqrt(np.mean((v-X@b)**2)),1.e-9)
    avg=np.maximum(normal(q,P@b,s),0.).mean()
    if len(q)<2 or np.ptp(q)==0:
        return avg,np.nan
    d=cdist(p,x)
    # Compute stable neighbours by their distance then row position.
    ix=np.lexsort((np.broadcast_to(np.arange(d.shape[1]),d.shape),d),axis=1)[:,:e+1]
    near=np.take_along_axis(d,ix,axis=1)
    w=np.exp(-near/np.maximum(1.e-12,near[:,0:1]))
    f=(w*v[ix]).sum(axis=1)/w.sum(axis=1)
    if np.ptp(f)<=1e-15:
        return avg,np.nan
    f=f-f.mean()
    q=q-q.mean()
    return avg,(f@q)/np.sqrt((f@f)*(q@q))


def run():
    panel=raw_inputs()
    folds=pd.read_csv(SRC/"folds.csv")
    trials=pd.read_csv(source,float_precision="round_trip")
    groups=trials.groupby(["serie","fold","h","k"],sort=False).indices
    shown=0
    score_err=0.
    rho_err=0.
    numeric_tie=0
    for row in folds.itertuples(index=False):
        series,f,h,k = row.serie,row.fold,row.h,row.k
        key=series,f,h,k
        y=panel[series]
        train_ids=set(range(8))-{f,(f+1)%8} if k==7 else {(f+i)%8 for i in (2,3,4)}
        train=np.isin(np.arange(8)[:,None],list(train_ids))
        valid=(np.arange(8)[:,None]==((f+1)%8))&(np.arange(110)[None,:]%2==1)
        base=legal(y,h,1,1)
        n,m=(train&base).sum(),(valid&base).sum()
        found={}
        for tau in (1,2,3,5,7):
            for e in range(1,21):
                if e==1 and tau!=1:continue
                ok=legal(y,h,e,tau)
                if (ok&train).sum()<max(n*.8,e+4) or (ok&valid).sum()<max(m*.8,1):
                    break
                s,r=regression(y,h,e,tau,ok,train,valid)
                found[e,tau]=(s,r,ok)
        if not found:
            assert key not in groups
            continue
        sub=trials.iloc[groups[key]]
        assert len(found)==len(sub)
        order={}
        for rec in sub.itertuples(index=False):
            s,r,_=found[rec.E,rec.tau]
            assert np.isfinite(s) and abs(rec.score-s)<=1.e-7,(key,s,rec.score)
            score_err=max(score_err,abs(rec.score-s))
            if not np.isfinite(r):
                assert np.isnan(rec.rho)
            else:
                assert np.isfinite(rec.rho) and abs(rec.rho-r)<=1.e-8
                rho_err=max(rho_err,abs(rec.rho-r))
            order[rec.E,rec.tau]=rec.score
        # Resolve any numerical ties using the actual double-precision values
        # in the machine-readable log, checking them against our own fit.
        def finalists(order):
            take=[]
            inter=base.copy()
            for emb in sorted(order,key=lambda t:(order[t],t)):
                proposal=inter&found[emb][2]
                if (proposal&train).sum()>=max(emb[0]+4,n*.8) and (proposal&valid).sum()>=max(1,m*.8):
                    take.append(emb)
                    inter=proposal
                    if len(take)==2:break
            return take
        own=finalists({k:v[0] for k,v in found.items()})
        logged=finalists(order)
        numeric_tie+=int(own!=logged)
        assert [(p.E,p.tau) for p in sub.itertuples() if p.finalist]==logged
        finite={(rec.E,rec.tau):rec.rho for rec in sub.itertuples() if np.isfinite(rec.rho)}
        if finite:
            assert min(finite,key=lambda p:(-finite[p],p))==(row.simplexE,row.simplexTau)
        else:
            assert np.isnan(row.simplexE)
        shown+=len(found)
    assert shown==len(trials)
    result=dict(models=shown,score_max_abs=float(score_err),rho_max_abs=float(rho_err),
                changed_finalist_order_alt_solver=numeric_tie,screen_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    print(result)
    (DIR/"audit_selection.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    run()

