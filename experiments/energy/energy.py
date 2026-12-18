"""Prospective calendar splits for the ONS Southeast/Centre-West stored energy series."""
from study import *
OPT={'maxiter':3000,'maxcor':50,'ftol':1e-10,'maxls':35}
def read_energy(monthly):
    assert sha256((D/'ear.csv').read_bytes()).hexdigest()=='b5e2f287132a502c34574b2101e665ec348ea500be7d98e4cea5e1ef915356e8'
    f=pd.read_csv(D/'ear.csv',parse_dates=['data'],float_precision='round_trip').set_index('data').ear/100
    assert f.index.equals(pd.date_range(f.index[0],f.index[-1])) and f.between(0,1).all()
    if monthly:f=f.resample('MS').mean().iloc[:-1]
    return f.index,f.to_numpy()[None,:]
def cal(dates,h,monthly):
    t=np.arange(len(dates))
    if monthly:
        val=dates.get_loc(CFG['monthly_validation_start'])-1;test=dates.get_loc(CFG['test_start'])-1
        ok=t>=0
    else:
        val=dates.get_loc(CFG['daily_validation_start']);test=dates.get_loc(CFG['test_start'])
        ok=dates.weekday==0
    return [(ok&m)[None,:] for m in [(t+h<=val),((t>=val)&(t+h<=test)),(t+h<=test),t>=test]]
def benchmark(y,h,e,tau,lib,qu,ths):
    x,z,*_=get(y,h,e,tau,lib);q,v,*_=get(y,h,e,tau,qu)
    d=cdist(q,x);d/=np.maximum(d.mean(1,keepdims=True),1e-12)
    X=np.column_stack([np.ones(len(x)),x]);Q=np.column_stack([np.ones(len(q)),q])
    losses={}
    for th in ths:
        w=np.exp(-2*th*(d-d.min(1,keepdims=True)))
        A=(w[:,:,None]*X).transpose(0,2,1)
        b=(np.linalg.pinv(A@X,rcond=1e-12)@(A@z)[...,None])[...,0]
        pred=(Q*b).sum(1)
        sd=np.sqrt((w*(z-b@X.T)**2).sum(1)/w.sum(1))
        losses[th]=censored(v,pred,sd)
    return losses
def run(h):
    monthly=h==1
    dates,y=read_energy(monthly)
    parts=cal(dates,h,monthly)
    taus=CFG['monthly_tau'] if monthly else CFG['daily_tau']
    top,common,res,n,nv=candidates(y,h,parts,taus)
    masks=[common&m for m in parts]
    tr,va,lib,test=masks
    name='monthly' if monthly else 'daily'
    folder=D/'energy_v2'/f'{name}_{h}'
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    for loss,e,tau,ok in res:
        rho=simplex(y,h,e,tau,ok&parts[0],ok&parts[1])
        rows.append(dict(E=e,tau=tau,loss=loss,rho=rho,finalist=int((e,tau) in top)))
    pd.DataFrame(rows).to_csv(folder/'screen.csv',index=False)
    a,b,c,d=(np.flatnonzero(m) for m in masks)
    assert max(a)+h<=min(b) and max(b)+h<=min(d) and max(c)+h<=min(d)
    print(name,h,top,len(a),len(b),len(c),len(d),dates[d[0]+h],dates[d[-1]+h],flush=True)
    v=benchmark(y,h,*top[0],tr,va,TH)
    theta=min(v,key=lambda t:v[t].mean())
    obs=benchmark(y,h,*top[0],lib,test,[theta,0])
    stamp=dates+pd.offsets.MonthEnd(0) if monthly else dates
    extra=dict(date=stamp[d+h].strftime('%Y-%m-%d'),issue=stamp[d].strftime('%Y-%m-%d'),classical=obs[theta],
               linear=obs[0],smap_theta=theta,persistence=abs(y[0,d+h]-y[0,d]))
    persist(folder,dict(serie=name,h=h,k=1,fold=0),y,h,top,masks,[('B',False,False),('BM',False,True)],
            CFG['monthly_half_lives'] if monthly else CFG['daily_half_lives'],extra,OPT)
if __name__=='__main__':
    for h in [1]+CFG['daily_horizons']:run(h)
    aggregate(D/'energy_v2')

