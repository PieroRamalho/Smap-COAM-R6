"""Recover selected forecasts under the earlier logit/positive cutoffs and compute S39."""
from ajustes import *
from engine import Fit
import engine,design
from scipy.special import betaincinv
K=['serie','fold','rep','day']
def one(job):
    name,fold,pairs,dec=job
    design.EPS=SENS['logit_epsilon']
    engine.EPS=SENS['positive_epsilon']
    y=series(name,fold,7)[1]
    ok=mask(y,1,*pairs[0])&mask(y,1,*pairs[-1])
    li,te=[p&ok for p in partition(y,fold,7)[-2:]]
    r,d=np.nonzero(te)
    out=dict(serie=name,fold=fold,rep=r+1,day=d+1,y=np.asarray(y[r,d+1]))
    levels=np.arange(1,SENS['quantile_levels']+1)/(SENS['quantile_levels']+1)
    for c in dec.itertuples():
        a=Fit(y,1,c.E,c.tau,li,te,True,False).predict(c.theta,c.H,0.)
        mass,mu,phi=[a[v][:,None] for v in ('p','mu','phi')]
        q=betaincinv(mu*phi,(1-mu)*phi,((levels-mass)/np.maximum(1.e-15,1-mass)).clip(0.,1.))
        u=out['y'][:,None]-q
        out[c.model]=np.mean(2*np.maximum(u*levels,u*(levels-1)),axis=1)
        out[c.model+'_check']=a['loss']
    return pd.DataFrame(out)
def run():
    f=pd.read_csv(CODE/'folds.csv').query('h==1 and k==7 and ncand>0 and test>0')
    dec=pd.read_csv(HERE/'eps_choices.csv',float_precision='round_trip')
    with mp.Pool(1) as pool:
        jobs=[(r.serie,r.fold,[(int(r.E),int(r.tau)),(int(r.E2),int(r.tau2))],dec[(dec.serie==r.serie)&(dec.fold==r.fold)&(dec.model!='G')]) for r in f.itertuples()]
        frame=pd.concat(pool.map(one,jobs),ignore_index=True)
    ref=pd.read_csv(HERE/'eps_pred.csv',float_precision='round_trip').set_index(K)
    test=frame.set_index(K).loc[ref.index]
    assert (test.y==ref.y).all() and len(frame)==len(ref)
    for m in ('J','T'):
        err=(ref[m]-test[m+'_check']).abs().max()
        assert err<1e-11
        print('integral loss error',m,err)
    frame[K+['y','J','T']].to_csv(HERE/'eps_grid.csv',index=False)
if __name__=='__main__':run()

