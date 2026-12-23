"""Tabulate the example from figures.py and the refit summary from short_check.py."""
from evaluate import *
from impute import series

def example():
    name=meta.serie.iloc[0]
    folder=D/'micro'/f'{name}_0_1_7'
    f=pd.read_csv(folder/'test.csv')
    a=pd.read_csv(folder/'choices.csv',float_precision='round_trip').set_index('model')
    c=a.loc['ZM_TS'];e=int(c.E);tau=int(c.tau);h=1
    sel=pd.read_csv(D/'folds.csv').iloc[0]
    y=series(name,0,7)[1]
    mask_all=mask(y,1,int(sel.E),int(sel.tau))&mask(y,1,int(sel.E2),int(sel.tau2))
    lib,test=[m&mask_all for m in partition(y,0,7)[-2:]]
    x,v,r,t=get(y,h,e,tau,lib);q,_,_,u=get(y,h,e,tau,test)
    idx=abs(u+1-55).argmin();day=u[idx]
    d=np.linalg.norm((link(x)-link(q[idx]))/np.maximum(link(x).std(0),1e-4),axis=1)
    w=np.exp(-2*c.theta*d/d.mean());a0=np.exp2(-abs(t-day)/c.H)
    num=np.load(folder/'forecast.npz')
    assert abs((w@a0)**2/np.sum((w*a0)**2)-num['ZM_TS_m'][idx])<1e-7
    pd.DataFrame([dict(serie=name,day=day+1,E=e,tau=tau,theta=c.theta,H=c.H,m=num['ZM_TS_m'][idx])]).to_csv(D/'tables/example.csv',index=False)


def short_check():
    x=read(D/'short_check/choices.csv').query('model=="B_TS"')
    a=read(D/'short_check/test.csv')
    b=read(D/'micro/test.csv')
    def ratio(df):
        g=df.query('h==1').groupby('serie')
        return 100*(g.B_ANCHOR.mean()/g.B_TS.mean()-1)
    r=ratio(a);large=ratio(b.query('k==7'))
    out=dict(n=len(x),fail=((x.validopt==0)|(x.testopt==0)).sum(),H1b=r.median(),p=signed(r),H1c=(r<large).sum())
    print(out)
    pd.DataFrame([out]).to_csv(O/'short_check.csv',index=False)


if __name__=="__main__":
    example()
    short_check()
