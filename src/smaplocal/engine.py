"""Conditional beta likelihood with a causal MA filter and frozen-regressor S-maps."""
if __package__:
    from .design import *
else:
    from design import *
EPS=CFG['positive_epsilon']
# Control only: add to each delay an indicator that its value is positive.
PRESENCE=False
from scipy.optimize import minimize
from scipy.special import digamma,polygamma
from scipy.signal import lfilter

def chains(y,h,e,tau,train,query,zib):
    # Index previous observable innovations, including non-scored intervening days.
    ok=mask(y,h,e,tau)
    if zib:ok[:,:-h]&=y[:,h:]>0
    def build(m):
        r,t=np.nonzero(m);past=np.zeros_like(m)
        for i in np.unique(r):
            # Only outcomes known at the latest emission for this replicate.
            past[i,:max(0,t[r==i].max()-h+1)]=ok[i,:max(0,t[r==i].max()-h+1)]
        return past
    # Separate training histories from held-out histories even for chronological folds.
    return build(train),build(query)
class Filter:
    """Stack independent causal chains. Resets after missing observations or a zero (ZIB)."""
    def __init__(self,y,h,e,tau,past,at,m,s,seen=None):
        r,t=np.nonzero(past)
        rr,tt=np.nonzero(at)
        ix=np.full(y.shape,-1,int);ix[r,t]=np.arange(len(t))
        self.lookup=np.where(tt>=h,ix[rr,np.maximum(0,tt-h)],-1)
        self.obs=link(np.asarray(y[r,t+h]))
        lagged=delays(y)[r[:,None],t[:,None]-np.arange(e)*tau]
        self.mat=np.column_stack([np.ones(len(r)),(link(lagged)-m)/s])
        if seen:self.mat=np.column_stack([self.mat,((lagged>0)-seen[0])/seen[1]])
        # Each row in idx is a chain ordered by emission day. Rectangular padding
        # cannot propagate to a later chain. Split by residue class modulo h.
        starts=np.nonzero((t<h)|(ix[r,np.maximum(0,t-h)]<0))[0]
        visits=[]
        while len(starts):
            visits.append(starts)
            nx=t[starts]+h
            starts=ix[r[starts],np.minimum(nx,y.shape[1]-1)]
            starts=starts[(nx<y.shape[1])&(starts>=0)]
        self.length=len(t)
        if not visits:self.idx=None;return
        idx=np.full((len(visits[0]),len(visits)),-1,int)
        prev=np.arange(len(visits[0]))
        for j,col in enumerate(visits):
            if j:
                orig=ix[r[col],t[col]-h]
                prev=order[orig]
            idx[prev,j]=col
            if not j:order=np.empty(len(t),int)
            order[col]=prev
        assert (idx>=0).sum()==len(t)
        self.idx=idx
    def residual(self,b,d,grad=False):
        if self.idx is None:return np.zeros(len(self.lookup)),None
        a=np.r_[self.obs-self.mat@b,0.]
        v=lfilter([1.],[1.,d],a[self.idx],axis=1)
        out=np.zeros(self.length+1);out[self.idx]=v;out[-1]=0
        if not grad:return out[self.lookup],None
        def adj(g):
            G=np.bincount(self.lookup+1,weights=g,minlength=self.length+1)
            G[0]=0
            w=lfilter([1.],[1.,d],G[self.idx+1][:,::-1],axis=1)[:,::-1]
            q=np.zeros(self.length+1);q[self.idx]=w;q[-1]=0
            dv=np.zeros_like(w);dv[:,1:]=-v[:,:-1]
            return -q[:-1]@self.mat,(w*dv).sum()
        return out[self.lookup],adj

def logitfit(x,z):
    b=np.zeros(x.shape[1]);b[0]=logit((z.sum()+.5)/(len(z)+1))
    def fn(b):
        a=x@b
        return np.sum(np.logaddexp(0,a)-z*a)+.5e-5*(b@b),x.T@(expit(a)-z)+1e-5*b
    return minimize(fn,b,jac=True,method='L-BFGS-B',bounds=[(-20,20)]*len(b),
                    options={'maxiter':90,**(CFG.get('optimizer') or {})}).x

def beta_obj(eta,u,l):
    phi=np.exp(l);mu=expit(eta.clip(-20,20));a=mu*phi;b=phi-a
    lu,lv=u
    da=digamma(a);db=digamma(b)
    ll=((a-1)*lu+(b-1)*lv-betaln(a,b)).sum()
    ge=phi*mu*(1-mu)*(lu-lv-da+db)*((eta>-20)&(eta<20))
    gp=(a*(lu-da)+b*(lv-db)).sum()+len(a)*phi*digamma(phi)
    return -ll,-ge,-gp

def global_fit(x,v,fil,optimizer=None):
    u=link(v);b=np.linalg.lstsq(x,u,rcond=1e-7)[0].clip(-12,12)
    var=np.var(u-x@b)
    l=np.log(np.clip(1/((v.mean()*(1-v.mean())+.0001)*(var+.0001)),1,1e5))
    ly=np.log(v),np.log1p(-v)
    def fn(coef):
        base=coef[:x.shape[1]]
        eta=x@base
        if fil:
            d=coef[-2];r,adj=fil.residual(base,d,True);eta+=d*r
        val,g,gp=beta_obj(eta,ly,coef[-1])
        gb=x.T@g
        if fil:
            le,ld=adj(d*g) if adj else (0.,0.)
            gb=np.r_[gb+le,g@r+ld]
        return val+5e-7*(coef@coef),np.r_[gb,gp]+1e-6*coef
    start=np.r_[b,0.,l] if fil else np.r_[b,l]
    fit=minimize(fn,start,jac=True,bounds=[(-25,25)]*len(b)+([(-.95,.95)] if fil else [])+[(-2.,16.)],
                 method='L-BFGS-B',options=optimizer or CFG.get('optimizer') or {'maxiter':130,'ftol':1e-10,'maxls':35})
    if not np.isfinite(fit.fun):raise ValueError('Nonfinite likelihood')
    return fit.x,fit.success

def info(eta,lp,full=False):
    phi=np.exp(lp);mu=expit(eta.clip(-20,20))
    a=phi*mu;b=phi-a;v=phi*mu*(1-mu)
    # Vectorized psi'(x) by recurrence then the asymptotic expansion above 8.
    def tri(x):
        z=x+8.;inv=1/z;u=inv**2
        ans=inv+u*(.5+inv*(1/6+u*(-1/30+u*(1/42+u*(-1/30+u*5/66)))))
        for j in range(8):ans+=1/(x+j)**2
        return ans
    ta=tri(a);tb=tri(b)
    return (ta+tb)*v*v,v*(a*ta-b*tb),a*a*ta+b*b*tb-phi*phi*tri(phi)
def beta_stats(X,b,u):
    # shape q x n, parameters q x (p + 1)
    eta=b[:,:-1]@X.T;lp=b[:, -1:]
    phi=np.exp(lp);mu=expit(eta.clip(-20,20));a=phi*mu;d=phi-a
    da=u[0]-digamma(a);db=u[1]-digamma(d)
    g=phi*mu*(1-mu)*(da-db)*(np.abs(eta)<20);gp=a*da+d*db+phi*digamma(phi)
    return g,gp,info(eta,lp)
def beta_update(X,b,stats,W):
    g,gp,(aa,ab,bb)=stats
    J=np.empty((len(W),X.shape[1]+1,X.shape[1]+1))
    J[:,:-1,:-1]=((W*aa)[:,:,None]*X).transpose(0,2,1)@X
    J[:,:-1,-1]=J[:,-1,:-1]=(W*ab)@X
    J[:,-1,-1]=(W*bb).sum(1)
    S=np.column_stack([(W*g)@X,(W*gp).sum(1)])
    return J,S
def step(J,S,ref,b,F,lam):
    G=J+lam*F
    score=S-lam*((b-ref)@F)
    G[:,np.arange(G.shape[1]),np.arange(G.shape[1])]+=1e-7
    z=np.linalg.solve(G,score[...,None])[...,0]
    return z/np.maximum(1.,np.abs(z).max(1,keepdims=True)/1.25)
def kernel(distance_ratio,time,theta,H):
    """Exponentially localised weights. The zero half-life code means no discount."""
    w=-2*theta*distance_ratio
    if H:w-=time*(np.log(2.)/H)
    return np.exp(w-w.max(1,keepdims=True))

def kish(w):
    return w.sum(1)**2/np.square(w).sum(1)

class Fit:
    def __init__(self,y,h,e,tau,train,query,zib,ma,optimizer=None,presence=None):
        x,v,r,t=get(y,h,e,tau,train)
        q,self.truth,self.rep,self.day=get(y,h,e,tau,query)
        assert len(q) and len(x)
        seen=None
        if (PRESENCE if presence is None else presence) and zib and (v>0).sum()>=2*e+4:
            # An indicator without variation in the library contributes nothing.
            seen=(x>0).mean(0),np.where((x>0).std(0)>0,(x>0).std(0),np.inf)
            px,pq=[((a>0)-seen[0])/seen[1] for a in (x,q)]
        self.presence=seen is not None
        m=link(x).mean(0);s=np.maximum(link(x).std(0),.0001)
        x=(link(x)-m)/s;q=(link(q)-m)/s
        self.d=cdist(q,x);self.d/=np.maximum(self.d.mean(1,keepdims=True),1e-12)
        self.time=np.abs(self.day[:,None]-t)
        self.x=X=np.column_stack([np.ones(len(x)),x]);self.q=Q=np.column_stack([np.ones(len(q)),q])
        if seen:
            self.x=X=np.column_stack([X,px]);self.q=Q=np.column_stack([Q,pq])
        self.zib=bool(zib and (v>0).sum()>=e+4)
        self.ma=ma;self.support_fail=bool(zib and not self.zib)
        pos=self.pos=(v>0) if self.zib else np.ones(len(v),bool)
        self.z=(v==0).astype(float)
        if self.zib:
            self.a=logitfit(X,self.z)
            self.p0=expit(X@self.a);self.v0=self.p0*(1-self.p0)
            self.IG=(X.T*self.v0)@X/len(v)
        u=v[pos].clip(EPS,1-EPS)
        self.lu=np.log(u),np.log1p(-u)
        fil=None
        if ma:
            lib,qq=chains(y,h,e,tau,train,query,self.zib)
            fil=Filter(y,h,e,tau,lib,train&(np.roll(y,-h,axis=1)>0) if self.zib else train,m,s,seen)
            testfil=Filter(y,h,e,tau,qq,query,m,s,seen)
        self.b,self.success=global_fit(X[pos],u,fil,optimizer)
        self.X,self.Q=X[pos],Q
        if ma:
            b,d=self.b[:-2],self.b[-2]
            self.X=np.column_stack([self.X,fil.residual(b,d)[0]])
            self.Q=np.column_stack([self.Q,testfil.residual(b,d)[0]])
        self.cache=beta_stats(self.X,self.b[None,:],self.lu)
        self.IF=beta_update(self.X,self.b,self.cache,np.ones((1,len(u))))[0][0]/len(v)
    def predict(self,theta,H,lam,full=True):
        w=kernel(self.d,self.time,theta,H)
        m=kish(w)
        W=w*(m/w.sum(1))[:,None];wp=W[:,self.pos]
        effective=wp.sum(1)**2/np.maximum(1e-200,np.square(wp).sum(1))
        short=effective<self.X.shape[1]+2
        b=np.tile(self.b,(len(w),1))
        p=np.zeros(len(b))
        if self.zib:a=np.tile(self.a,(len(w),1))
        if theta or H:
            for it in range(CFG['fisher_steps'] if full else 1):
                stats=self.cache if it==0 else beta_stats(self.X,b,self.lu)
                J,g=beta_update(self.X,b,stats,wp)
                delta=step(J,g,self.b,b,self.IF,lam)
                b+=delta
                b[:,:-1]=b[:,:-1].clip(-25,25);b[:,-1]=b[:,-1].clip(-2,16)
                b[short]=self.b
                if self.zib:
                    prob=self.p0 if it==0 else expit(a@self.x.T)
                    j=((W*prob*(1-prob))[:,:,None]*self.x).transpose(0,2,1)@self.x
                    g=(W*(self.z-prob))@self.x
                    move=step(j,g,self.a,a,self.IG,lam)
                    a=(a+move).clip(-20,20)
                    if np.max(np.abs(move))>2e-5:continue
                if np.max(np.abs(delta[~short]),initial=0)<2e-5:break
        if self.zib:p=expit((a*self.q).sum(1))
        mu=expit((b[:,:-1]*self.Q).sum(1).clip(-20,20));phi=np.exp(b[:,-1])
        loss=crps(self.truth,mu,phi,p)
        assert np.isfinite(loss).all()
        return dict(y=self.truth,p=p,mu=mu,phi=phi,loss=loss,m=m,short=short)

