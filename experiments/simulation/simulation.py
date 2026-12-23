"""G,T,S,TS as in sim_metodo.py, with the registered clipping rule. Constant ARMA control M."""
from study import *
import design
LAWS=('G','T','S','TS','M')
def generate(law,index):
    rng=np.random.default_rng(CFG['seed']+1000*LAWS.index(law)+index)
    y=np.zeros((8,110));p=y.copy();mu=y.copy();innov=y.copy()
    def level(z,t):
        w=expit((max(0,t)-45)/8)
        if law in ('G','M'):return -1.9
        if law=='T':return -2.9+2*w
        b=-2.9 if law=='S' else -3.7+1.6*w
        return b+2*expit(3*(z-b-.9))
    for r in range(len(y)):
        u2=u1=level(-1.9,0)+rng.normal(0,.4)
        shock=0.
        for t in range(-30,110):
            c=level(u1,t)
            eta=c+.4*(u1-c)+.1*(u2-c)+(CFG['moving_average']*shock if law=='M' else 0.)
            m=expit(eta)
            pi=0. if law=='M' else expit(-2.-.35*(u1+1.9))
            obs=0. if rng.random()<pi else rng.beta(m*CFG['precision'],(1-m)*CFG['precision'])
            if t>=0:
                y[r,t]=obs;p[r,t]=pi;mu[r,t]=m;innov[r,t]=shock
            u2,u1=u1,float(link(obs))
            shock=u1-eta if obs else 0.
    return y,p,mu,innov
def smap(y,lib,qu,ths):
    x,z,*_=get(y,1,CFG['E'],CFG['tau'],lib);q,v,*_=get(y,1,CFG['E'],CFG['tau'],qu)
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
def sim(job):
    law,i,k,*bound=job
    # The control bounds the observed state of the generator and of the predictors.
    design.EPS=bound[0] if bound else CFG['logit_epsilon']
    folder=D/('simulation_bounded' if bound else 'simulation')/f'{law}_{i}_{k}'
    if (folder/'ok').exists():return
    y,p,mu,innov=generate(law,i)
    masks=[mask(y,1,CFG['E'],CFG['tau'])&m for m in partition(y,0,k)]
    tr,va,lib,test=masks
    r,t=np.nonzero(test)
    theta=min((s.mean(),th) for th,s in smap(y,tr,va,TH).items() if th>0)[1]
    classical=smap(y,lib,test,[0.,theta])
    pi,m=p[r,t+1],mu[r,t+1]
    extra=dict(oracle=crps(y[r,t+1],m,CFG['precision'],pi),true_p=pi,true_mu=m,SMAP=classical[theta],
               linear=classical[0.],resid=innov[r,t+1],smap_theta=theta)
    families=[('B',False,False)]
    if law!='M':families.append(('Z',True,False))
    if k==7:families.append(('BM',False,True) if law=='M' else ('ZM',True,True))
    persist(folder,dict(serie=law,fold=i,k=k,h=1),y,1,[(CFG['E'],CFG['tau'])],masks,families,extra=extra)
if __name__=='__main__':
    jobs=[(l,i,k) for i in range(CFG['panels']) for k in CFG['library_sizes'] for l in CFG['laws'] if not (l=='M' and k==3)]
    workers=int(os.environ.get('WORKERS','1'))
    launch(jobs,sim,D/'simulation',workers)
    control=CFG.get('bounded')
    if control:
        jobs=[(l,i,7,control['logit_epsilon']) for i in range(CFG['panels']) for l in control['laws']]
        launch(jobs,sim,D/'simulation_bounded',workers)

