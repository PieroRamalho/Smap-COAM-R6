"""Independent score and recursion checks, without importing the benchmark implementation."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import expit,logit
from scipy.stats import beta
from scipy.integrate import quad
from math import log,exp,log1p,expm1,fsum
D=Path(__file__).resolve().parent
R=D/'ribeiro'
def read(p):return pd.read_csv(p,float_precision='round_trip')
def integral(y,F):
    return quad(lambda x:F(x)**2,0,y,epsabs=1e-11,limit=200)[0]+quad(lambda x:(1-F(x))**2,y,1,epsabs=1e-11,limit=200)[0]
def cdf(mu,k,law):
    if law=='UBXII':
        b=log(2)/log1p((-log(mu))**k)
        return lambda x: exp(-b*log1p((-log(x))**k))
    if law=='KARMA':
        b=log(.5)/log1p(-mu**k)
        return lambda x:-expm1(b*log1p(-x**k))
    f=beta(mu*k,(1-mu)*k)
    return lambda x:f.cdf(x)
def check():
    src=read(D/'ear.csv')
    dates=[];months=[]
    for date,g in src.groupby(src.data.str[:7]):
        if len(g)==pd.Period(date).daysinmonth:
            dates.append(date);months.append(fsum(g.ear)/(100*len(g)))
    assert dates[-1]=='2026-09'
    params=read(R/'parameters.csv')
    forecasts=read(R/'forecasts.csv')
    mxmu=mxscore=mxhist=0
    for p in params.itertuples():
        phase=2*np.pi*np.arange(1,len(months)+1)/12
        season=p.cosine*np.cos(phase)+p.sine*np.sin(phase)
        L=logit(months)
        prev=0.
        f=forecasts[(forecasts.family==p.family)&(forecasts.q==p.q)].set_index('month')
        assert len(f)==93 and list(f.index)==dates[p.n_train:]
        for j in range(2,len(months)):
            eta=p.intercept+season[j]+p.phi1*(L[j-1]-season[j-1])+p.phi2*(L[j-2]-season[j-2])+p.theta*prev
            prev=L[j]-eta
            if j<p.n_train:continue
            obs=f.loc[dates[j]]
            mu=expit(eta)
            mxmu=max(mxmu,abs(mu-obs.mu),abs(p.shape-obs['shape']),abs(months[j]-obs.y))
            if p.family!='BARMA' or j%12==0:
                mxscore=max(mxscore,abs(obs.crps-integral(obs.y,cdf(mu,p.shape,p.family))))
    for law,f in read(R/'reference.csv').groupby('family'):
        assert len(f)==10
        err=f.point-f.y
        mxhist=max(mxhist,abs((err**2).expanding().mean()-f.mse).max(),abs(100*(err/f.y).abs().expanding().mean()-f.mape_pct).max())
    msg=f'Recursions {len(forecasts)}. Max absolute errors: parameters or response {mxmu:.3g}, score {mxscore:.3g}, historical running errors {mxhist:.3g}.'
    print(msg)
    assert mxmu<1e-11 and mxscore<1e-8 and mxhist<1e-9
    (D.parent/'registro/check_energy.txt').write_text(msg+'\n',encoding='utf8')
if __name__=='__main__':check()

