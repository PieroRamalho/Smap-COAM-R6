if __package__:
    from .engine import *
    from .impute import series
else:
    from engine import *
    from impute import series
from scipy.optimize import minimize_scalar
from scipy.special import betaincinv
import time, multiprocessing as mp, sys, json
TH=np.array(CFG['theta'],dtype=float)
PEN=float(CFG['penalty'])
def profiles(f,half):
    # Single Fisher scoring step at the global parameter. Cache sufficient statistics.
    X=f.X
    g,gp,(aa,ab,bb)=f.cache
    stats=np.column_stack([X*g.T,gp.T,(aa.ravel()[:,None,None]*X[:,:,None]*X[:,None,:]).reshape(len(X),-1),X*ab.T,bb.T])
    if f.zib:
        A=f.x
        zero=np.column_stack([A*(f.z-f.p0)[:,None],(f.v0[:,None,None]*A[:,:,None]*A[:,None,:]).reshape(len(A),-1)])
    results=[]
    for H in half_lives(half):
        w=np.exp(-2*TH[:,None,None]*f.d[None,:,:])
        if H:w*=np.exp2(-f.time/H)
        q=len(f.Q)
        W=w.reshape(len(TH)*q,-1)
        W/=np.maximum(1e-280,W.max(1,keepdims=True))
        W*=W.sum(1,keepdims=True)/np.maximum(1e-280,np.square(W).sum(1,keepdims=True))
        wp=W[:,f.pos]
        short=wp.sum(1)**2/np.maximum(1e-200,np.square(wp).sum(1))<X.shape[1]+2
        T=wp@stats;p=X.shape[1];S=T[:,:p+1]
        J=np.empty((len(W),p+1,p+1))
        J[:,:p,:p]=T[:,p+1:p+1+p*p].reshape(-1,p,p)
        J[:,:p,p]=J[:,p,:p]=T[:,-p-1:-1];J[:,p,p]=T[:,-1]
        if f.zib:
            Z=W@zero;r=A.shape[1]
            JJ=Z[:,r:].reshape(-1,r,r)
        for lam in [0.,PEN]:
            b=f.b+step(J,S,f.b,f.b,f.IF,lam)
            b[:,:-1]=b[:,:-1].clip(-25,25);b[:,-1]=b[:,-1].clip(-2,16)
            b[short]=f.b
            phi=np.exp(b[:,-1].reshape(-1,q))
            mu=expit(np.einsum('tni,ni->tn',b[:,:-1].reshape(-1,q,p),f.Q).clip(-20,20))
            prob=0.
            if f.zib:
                a=(f.a+step(JJ,Z[:,:r],f.a,f.a,f.IG,lam)).clip(-20,20)
                prob=expit(np.einsum('tni,ni->tn',a.reshape(-1,q,r),f.q))
            scores=crps(f.truth[None,:],mu,phi,prob).mean(1)
            for t,s in zip(TH,scores):
                if H or t:results.append((float(s),float(t),float(H),lam))
    return results
def restrict(t,H,l):
    yield 'ANCHOR'
    if l:return
    yield 'TS'
    if H==0:yield 'LOCAL'
    if t==0:yield 'TIME'
    if t==0 and H==0:yield 'GLOBAL'
def choose(y,h,top,masks,families,half,detail=False,optimizer=None,final=None):
    # The test stage may use delay coordinates completed with all reference replicates.
    final=y if final is None else final
    tr,va,lib,test=masks
    predictions={};choices={};logs=[]
    for label,zib,ma in families:
        fits={};cache={};approx={}
        def score(k):
            if k not in cache:
                e,tau,t,H,l=k
                cache[k]=float(fits[e,tau].predict(t,H,l)['loss'].mean())
            return cache[k]
        for e,tau in dict.fromkeys(top):
            f=fits[e,tau]=Fit(y,h,e,tau,tr,va,zib,ma,optimizer)
            score((e,tau,0.,0.,0.))
            profile=profiles(f,half)
            for s,t,H,l in profile:approx[e,tau,t,H,l]=s
            for mode in ['TIME','LOCAL','TS','ANCHOR']:
                v=min(v for v in profile if mode in restrict(*v[1:]) and ((v[3]>0)==(mode=='ANCHOR')))
                score((e,tau,*v[1:]))
        def best(mode):
            return min((key for key in cache if mode in restrict(*key[2:])),key=lambda k:(cache[k],k))
        e,tau,t,H,l=best('TS')
        j=list(TH).index(t)
        bracket=TH[max(j-1,0)],TH[min(j+1,len(TH)-1)]
        minimize_scalar(lambda u:score((e,tau,float(u),H,0.)),method='bounded',bounds=bracket,
                        options={'xatol':CFG['theta_tolerance'],'maxiter':CFG['theta_refinements']})
        if detail:
            for k,s in cache.items():
                f=fits[k[:2]]
                logs.append((label,*k,s,approx.get(k),f.success,f.support_fail))
        testfit={};pred={}
        for mode in ['GLOBAL','TIME','LOCAL','TS','ANCHOR']:
            k=best(mode);e,tau,t,H,l=k
            if (e,tau) not in testfit:
                testfit[e,tau]=Fit(final,h,e,tau,lib,test,zib,ma,optimizer)
            f=testfit[e,tau]
            if k not in pred:pred[k]=f.predict(t,H,l)
            out=pred[k];id=label+'_'+mode
            predictions[id]=out
            choices[id]=dict(E=e,tau=tau,theta=t,H=H,lam=l,val=cache[k],validopt=int(fits[e,tau].success),
                            testopt=int(f.success),fallback=int(f.support_fail),m=float(np.median(out['m'])),
                            short=int(out['short'].sum()),ma_coef=float(f.b[-2]) if ma else 0.)
    if 'Z_ANCHOR' in predictions and 'B_ANCHOR' in predictions:
        winner=min(['B_ANCHOR','Z_ANCHOR'],key=lambda k:choices[k]['val'])
        predictions['SELECT']=predictions[winner]
        choices['SELECT']={**choices[winner],'family':winner[0]}
    return predictions,choices,logs

def persist(folder,meta,y,h,top,masks,families,half=None,extra=None,optimizer=None,final=None):
    folder.mkdir(exist_ok=True,parents=True)
    if (folder/'ok').exists():return
    tic=time.monotonic()
    if half is None: half=CFG['half_lives']
    predictions,choices,logs=choose(y,h,top,masks,families,half,True,optimizer,final)
    rep,day=np.nonzero(masks[-1])
    target=np.asarray(y[rep,day+h])
    cols=dict(**meta,rep=rep+1,day=day+1,y=target)
    dist=dict()
    for key,v in predictions.items():
        assert np.array_equal(v['y'],target)
        for nm in ['p','mu','phi','m','short']:dist[key+'_'+nm]=v[nm]
        cols[key]=v['loss']
    if 'SELECT' in predictions:
        v=predictions['SELECT'];p=v['p'];mu=v['mu'];phi=v['phi']
        def quant(q):
            pos=np.maximum(0,(q-p)/np.maximum(1e-15,1-p))
            return betaincinv(mu*phi,(1-mu)*phi,pos)
        cols['lower']=quant(.05);cols['upper']=quant(.95)
        # A displayed upper quantile can round to 1, outside the positive component.
        cols['cover']=(target>=cols['lower'])&(target<=cols['upper'])&(target<1)
        u=np.random.default_rng(CFG['seed']+int(meta.get('fold',0))+h*100+int(meta.get('k',0))*10000+sum((i+1)*ord(c) for i,c in enumerate(meta['serie']))).random(len(day))
        cols['PIT']=np.where(target==0,u*p,p+(1-p)*betainc(mu*phi,(1-mu)*phi,target))
    if extra is not None:cols.update(extra)
    pd.DataFrame(cols).to_csv(folder/'test.csv',index=False)
    pd.DataFrame([dict(**meta,model=k,**v) for k,v in choices.items()]).to_csv(folder/'choices.csv',index=False)
    pd.DataFrame(logs,columns='family E tau theta H lam CRPS one_step opt_ok fallback'.split()).to_csv(folder/'validation.csv',index=False)
    np.savez_compressed(folder/'forecast.npz',**dist)
    (folder/'ok').write_text(str(time.monotonic()-tic))
def micro(row):
    n,f,h,k=row.serie,int(row.fold),int(row.h),int(row.k)
    y,final=series(n,f,k)
    top=[(int(row.E),int(row.tau)),(int(row.E2),int(row.tau2))]
    common=mask(y,h,*top[0])&mask(y,h,*top[1])
    masks=[common&p for p in partition(y,f,k)]
    assert [int(t.sum()) for t in masks]==[row.train,row.val,row.refit,row.test]
    families=[('B',False,False)]
    if k==7:families.extend([('Z',True,False),('ZM',True,True)])
    return persist(D/'micro'/f'{n}_{f}_{h}_{k}',dict(serie=n,fold=f,h=h,k=k),y,h,top,masks,families,final=final)
def aggregate(path):
    for n in ['choices','test']:
        files=sorted(path.glob('*/'+n+'.csv'))
        pd.concat([pd.read_csv(p,float_precision='round_trip') for p in files],ignore_index=True).to_csv(path/(n+'.csv'),index=False)
def launch(jobs,task,path,workers):
    t=time.monotonic()
    with mp.Pool(workers) as pool:
        for i,_ in enumerate(pool.imap_unordered(task,jobs)):
            if (i+1)%40==0:print(i+1,len(jobs),round(time.monotonic()-t,1),flush=True)
    aggregate(path)
    print('Done',len(jobs),round(time.monotonic()-t,1),flush=True)
if __name__=='__main__':
    rows=pd.read_csv(D/'folds.csv').query('ncand>0 and test>0')
    from types import SimpleNamespace
    jobs=[SimpleNamespace(**d) for d in rows.to_dict('records')]
    if '--check' in sys.argv:
        t=time.monotonic();micro(jobs[0]);print(time.monotonic()-t)
    else:
        launch(jobs,micro,D/'micro',int(os.environ.get('WORKERS','5')))

