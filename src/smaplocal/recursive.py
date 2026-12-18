"""Exploratory variant D at monthly frequency, including a like-for-like frozen optimiser."""
from energy import *
def compare(force=False):
    dates,y=read_energy(True);parts=cal(dates,1,True)
    top,common,*_=candidates(y,1,parts,CFG['monthly_tau'])
    lib,test=[common&p for p in parts[2:]]
    f=D/'energy_v2/monthly_1'
    c=pd.read_csv(f/'choices.csv',float_precision='round_trip').set_index('model').loc['BM_LOCAL']
    e,tau=int(c.E),int(c.tau)
    if force and c.theta!=0:return
    if force:c=c.copy();c['theta']=CFG['recursive_fixed_theta']
    fit=Fit(y,1,e,tau,lib,test,False,True,OPT)
    xx,v,*_=get(y,1,e,tau,lib)
    m=link(xx).mean(0);s=np.maximum(link(xx).std(0),.0001)
    hist,future=chains(y,1,e,tau,lib,test,False)
    L=Filter(y,1,e,tau,hist,lib,m,s)
    Q=Filter(y,1,e,tau,future,test,m,s)
    prior=Filter(y,1,e,tau,future,future,m,s)
    priorz=np.column_stack([Q.mat,prior.residual(fit.b[:-2],fit.b[-2])[0]])
    issue=np.nonzero(future)[1]
    assert np.max(abs(Q.residual(fit.b[:-2],fit.b[-2])[0]-fit.Q[:,-1]))<1e-10
    records=[]
    testdata=pd.read_csv(f/'test.csv',float_precision='round_trip')
    if force:testdata['BM_LOCAL']=fit.predict(CFG['recursive_fixed_theta'],0.,0.)['loss']
    for i,target in enumerate(fit.truth):
        out={'date':testdata.date.iat[i],'y':target,'theta':c.theta,'A':testdata.BM_LOCAL.iat[i]}
        w=np.exp(-2*c.theta*(fit.d[i]-fit.d[i].min()))
        w*=w.sum()/(w@w)
        for recursive in [False,True]:
            model='D' if recursive else 'frozen'
            def objective(coef):
                beta=coef[:-2];d=coef[-2];lp=coef[-1];phi=np.exp(lp)
                if recursive:r,adj=L.residual(beta,d,True)
                else:r=fit.X[:,-1]
                eta=fit.x@beta+d*r
                mu=expit(eta.clip(-20.,20.))
                a=mu*phi;b=phi-a
                da=fit.lu[0]-digamma(a);db=fit.lu[1]-digamma(b)
                ge=phi*mu*(1-mu)*(da-db)*w*(abs(eta)<20)
                glp=w@(a*da+b*db+phi*digamma(phi))
                gb=fit.x.T@ge;gd=ge@r
                if recursive:
                    ab,ad=adj(ge*d)
                    gb+=ab;gd+=ad
                ll=w@((a-1)*fit.lu[0]+(b-1)*fit.lu[1]-betaln(a,b))
                return -ll+5e-7*(coef@coef),-np.r_[gb,gd,glp]+1e-6*coef
            res=minimize(objective,fit.b,jac=True,bounds=[(-25,25)]*(e+1)+[(-.95,.95),(-2,16)],
                         method='L-BFGS-B',options=OPT)
            beta,d,lp=res.x[:-2],res.x[-2],res.x[-1]
            r=Q.residual(beta,d)[0][i] if recursive else fit.Q[i,-1]
            mu=expit(np.clip(fit.q[i]@beta+d*r,-20,20))
            out[model]=crps(target,mu,np.exp(lp))
            out[model+'_ok']=int(res.success)
            out[model+'_mu']=mu;out[model+'_phi']=np.exp(lp);out[model+'_d']=d
            if recursive:
                out['error']=abs(d*(r-fit.Q[i,-1]))
                out['delta']=np.linalg.norm(res.x[:-1]-fit.b[:-1])
                B=np.linalg.norm(np.vstack([priorz[issue<fit.day[i]],fit.Q[i]]),axis=1).max()
                out['bound']=abs(d)/(1-abs(d))*B*out['delta']
                assert out['error']<=out['bound']+1e-9
        records.append(out)
    frame=pd.DataFrame(records)
    frame.to_csv(f/('recursive_fixed.csv' if force else 'recursive.csv'),index=False)
    print(frame[['A','D','frozen','D_ok','frozen_ok','theta']].mean().to_string())
if __name__=='__main__':compare();compare(True)

