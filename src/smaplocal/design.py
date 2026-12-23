"""Rebuild origin masks from the QC tables. All internal indices are zero-based."""
from pathlib import Path
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[v]='1'
import numpy as np, pandas as pd
from zipfile import ZipFile
from hashlib import sha256
from scipy.special import expit,logit,ndtr,betaln,betainc,betaincinv
from scipy.spatial.distance import cdist
from functools import lru_cache
from itertools import product
if __package__:
    from .settings import CFG, half_lives
else:
    from settings import CFG, half_lives
D=Path(__file__).resolve().parent
if __package__:
    D=D.parents[1]/'data'/'processed'
meta=pd.read_csv(D/'series_info.csv',usecols=['serie','conjunto']) if (D/'series_info.csv').exists() else None
if meta is not None:assert meta.serie.nunique()==len(meta)==45
EPS=CFG['logit_epsilon']
def link(y):return logit(np.clip(y,EPS,1-EPS))
@lru_cache(None)
def data():
    with ZipFile(D/'inputs.zip') as archive:
        hashes = dict(reversed(line.split()) for line in (D/'inputs.sha256').read_text().splitlines())
        assert set(hashes)==set(archive.namelist())
        for fname,digest in hashes.items():
            assert sha256(archive.read(fname)).hexdigest()==digest, fname
    out={}
    with ZipFile(D/'inputs.zip') as z:
        read=lambda n:pd.read_csv(z.open(n),float_precision='round_trip')
        qc=read('sample_info.csv')
        for gr,df in meta.groupby(meta.serie.str[:2]):
            a=read('abundance_'+gr+'.csv').set_index(['replicate','time']).sort_index()
            q=qc.loc[qc.treat2==gr].set_index(['replicate.id','time']).sort_index()
            assert a.index.equals(q.index) and list(a.index)==list(product(range(1,9),range(1,111)))
            for name in df.serie:
                y=a[name[3:]].to_numpy()
                y=np.where((q.missing.to_numpy()=='N')&np.isfinite(y),y,np.nan).reshape(8,110)
                assert np.nanmin(y)>=0 and np.nanmax(y)<=1
                out[name]=y
    return out
class Completed(np.ndarray):
    """Observations with a second array that supplies missing delay coordinates."""
    fill=None
def completed(y,fill):
    assert np.array_equal(y[np.isfinite(y)],fill[np.isfinite(y)])
    out=np.array(y).view(Completed);out.fill=np.asarray(fill)
    return out
def delays(y):
    fill=getattr(y,'fill',None)
    return y if fill is None or callable(fill) else fill
def mask(y,h,e,tau):
    ok=np.isfinite(np.asarray(y));past=np.isfinite(delays(y))
    ans=np.zeros_like(ok)
    ans[:,:-h]=ok[:,h:]&ok[:,:-h]
    for j in range(1,e):
        s=j*tau
        ans[:,:s]=False
        if s>=y.shape[1]:break
        ans[:,s:] &= past[:,:-s]
    return ans
def partition(y,fold,k):
    rel=(np.arange(len(y))[:,None]-fold)%len(y)
    even=np.arange(y.shape[1])%2==1
    return ((rel>1)&(rel<=k+1),(rel==1)&even,(rel>0)&(rel<=k),(rel==0)&even)
def get(y,h,e,tau,m):
    r,t=np.nonzero(m)
    X=delays(y)[r[:,None],t[:,None]-np.arange(e)*tau]
    return X,np.asarray(y[r,t+h]),r,t
def censored(y,mu,s):
    s=np.maximum(s,1e-9)
    def A(z):
        z=np.asarray(z);f=ndtr(z);g=np.exp(-0.5*z*z)/np.sqrt(2*np.pi)
        return z*f*f+2*f*g-ndtr(np.sqrt(2)*z)/np.sqrt(np.pi)
    return np.maximum(0,s*(A((y-mu)/s)-A(-mu/s)+A((mu-y)/s)-A((mu-1)/s)))
def crps(y,mu,phi,p=0):
    a=mu*phi;b=phi-a
    abs1=y*(2*betainc(a,b,y)-1)+mu*(1-2*betainc(a+1,b,y))
    half=2*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/phi
    return p*y+(1-p)*abs1-p*(1-p)*mu-(1-p)**2*half

def quantile_crps(y,mu,phi,p=0,levels=39):
    """Historical equal-weight score. Inputs broadcast over forecast origins.

    Keep the clipping convention and arithmetic of exports/evaluate.py.
    This score is a sensitivity diagnostic on already selected forecasts.
    """
    if levels < 1:
        raise ValueError("At least one interior quantile is required")
    y,mu,phi,p=[x[...,None] for x in np.broadcast_arrays(y,mu,phi,p)]
    v=np.arange(1,levels+1)/(levels+1)
    u=np.clip((v-p)/np.maximum(1e-15,1-p),0,1)
    q=betaincinv(mu*phi,(1-mu)*phi,u)
    e=y-q
    return 2*np.mean((v-(e<0))*e,axis=-1)

def fast(y,h,e,tau,lib,val):
    x,v,r,t=get(y,h,e,tau,lib)
    q,w,*_=get(y,h,e,tau,val)
    m=x.mean(0);s=x.std(0)+1e-12
    X=np.column_stack([np.ones(len(x)),(x-m)/s]);Q=np.column_stack([np.ones(len(q)),(q-m)/s])
    b=np.linalg.lstsq(X,v,rcond=None)[0]
    return censored(w,Q@b,np.sqrt(np.mean((v-X@b)**2))).mean()
def simplex(y,h,e,tau,lib,val):
    x,v,r,t=get(y,h,e,tau,lib)
    q,w,*_=get(y,h,e,tau,val)
    if len(w)<2 or not np.ptp(w):return np.nan
    dist=cdist(q,x)
    idx=dist.argsort(axis=1,kind='stable')[:,:e+1]
    sd=np.take_along_axis(dist,idx,axis=1)
    W=np.exp(-sd/np.maximum(1e-12,sd[:,:1]))
    pred=(W*v[idx]).sum(1)/W.sum(1)
    return np.corrcoef(w,pred)[0,1] if np.ptp(pred)>1e-15 else np.nan
def candidates(y,h,parts,taus,limit=None,retention=None):
    if limit is None:limit=CFG.get('max_E',20)
    if retention is None:retention=CFG.get('retention',.8)
    tr,va=parts[:2]
    base=mask(y,h,1,1)
    n=(base&tr).sum();nv=(base&va).sum()
    res=[]
    for tau in taus:
        ok=base.copy()
        for e in range(1,limit+1):
            if e>1:
                s=(e-1)*tau
                if s>=y.shape[1]:break
                ok[:,:s]=False
                ok[:,s:] &= np.isfinite(delays(y)[:,:-s])
            elif tau!=1:continue
            if (ok&tr).sum()<max(e+4,n*retention) or (ok&va).sum()<max(1,nv*retention):break
            res.append((fast(y,h,e,tau,ok&tr,ok&va),e,tau,ok.copy()))
    if not res:return [],base,[],n,nv
    res.sort(key=lambda l:l[:3])
    common=base.copy();top=[]
    for loss,e,tau,ok in res:
        inter=common&ok
        if (inter&tr).sum()>=max(e+4,n*retention) and (inter&va).sum()>=max(1,nv*retention):
            top.append((e,tau));common=inter
            if len(top)==2:break
    return top,common,res,n,nv
def screen(job):
    from impute import series
    name,fold,h,k=job;y=series(name,fold,k)[0];parts=partition(y,fold,k)
    top,common,res,n,nv=candidates(y,h,parts,CFG['tau'])
    masks=[common&p for p in parts]
    row=dict(serie=name,fold=fold,h=h,k=k,nbase=n,vbase=nv,tbase=int((mask(y,h,1,1)&parts[3]).sum()),
             train=masks[0].sum(),val=masks[1].sum(),refit=masks[2].sum(),test=masks[3].sum(),ncand=len(res))
    items=[];orig=[]
    if res:
        row.update(E=top[0][0],tau=top[0][1],E2=top[-1][0],tau2=top[-1][1],maxE=max(i[1] for i in res))
        for loss,e,tau,ok in res:
            rho=simplex(y,h,e,tau,ok&parts[0],ok&parts[1])
            items.append((*job,e,tau,loss,rho,int((e,tau) in top)))
        finite=[i for i in items if np.isfinite(i[7])]
        if finite:
            best=min(finite,key=lambda i:(-i[7],i[4],i[5]))
            row.update(simplexE=best[4],simplexTau=best[5])
        if k==7 and row['test']>0:
            for part,m in zip(('train','val','refit','test'),masks):
                orig.extend([(*job,*top[0],part,r+1,t+1) for r,t in zip(*np.nonzero(m))])
    return row,items,orig
def run(jobs=None):
    import csv,time,multiprocessing as mp
    start=time.monotonic()
    if jobs is None:jobs=[(n,f,h,k) for k in [7,3] for h in (CFG['horizons'] if k==7 else CFG['short_horizons']) for n in meta.serie for f in range(8)]
    rows=[]
    with mp.Pool(int(os.environ.get('WORKERS',8))) as pool,(D/'screen.csv').open('w',newline='') as s,(D/'manifest.tmp').open('w',newline='') as m:
        a=csv.writer(s);b=csv.writer(m)
        a.writerow('serie fold h k E tau score rho finalist'.split())
        b.writerow('serie fold h k E tau part rep day'.split())
        for i,(row,items,orig) in enumerate(pool.imap(screen,jobs,chunksize=4)):
            rows.append(row);a.writerows(items);b.writerows(orig)
            if i%180==179:print(i+1,round(time.monotonic()-start,1),flush=True)
    (D/'manifest.tmp').replace(D/'manifest.csv')
    f=pd.DataFrame(rows);f.to_csv(D/'folds.csv',index=False)
    print(f.query('ncand>0 & test>0').groupby(['k','h']).agg({'serie':['size','nunique'],'test':'sum','E':'mean','maxE':'max'}))
if __name__=='__main__':run()

