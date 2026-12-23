"""Prepare plot-only exports from the verified ARMA-EDM manuscript."""
from pathlib import Path
import ast
import re
import sys
import shutil

here = Path(__file__).resolve().parent
src = here.parents[1] / "entrega"
sys.path.insert(0, str(src / "codigo"))
from design import D, meta, mask, data, partition, get, link, pd, np, betainc
from impute import series

package = here.parents[1] / "replica"
plot = package / "figures"
csv = plot / "data"
csv.mkdir(parents=True,exist_ok=True)

def output(key, obj):
    df = pd.DataFrame(obj)
    df.to_csv(csv/(key+'.csv'),index=False,encoding='utf8',lineterminator='\n')
    print(key, len(df))

template=(D/'figures.py').read_text(encoding="utf8")
pairs=ast.literal_eval(re.search(r'    pairs=(.*)',template).group(1))
models=[("Z_GLOBAL","Global AR"),("Z_TS","Local AR"),("ZM_TS","Local with residual")]

# Generate the coordinates by exactly the same preliminary calculations as figures.example.
def example():
    name=meta.serie.iloc[0]
    folder=D/'micro'/f'{name}_0_1_7'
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
    tt=day-tau*np.arange(e)
    output("1A_history",dict(day=np.arange(1,day+2),abundance=np.asarray(y)[0,:day+1],highlight=np.isin(np.arange(day+1),tt).astype(int)))
    output("1B_kernel",dict(library_day=t+1,relative_distance=d/d.mean(),state=w,time=a0,both=w*a0))
    blocks=dict(library_day=np.arange(1,111))
    params=dict(series=name,day=day+1,E=e,tau=tau,theta=c.theta,H=c.H)
    for val,tag in [(w,'state'),(a0,'time'),(w*a0,'both')]:
        block=np.bincount(t+1,val,minlength=111)/val.sum()*100
        blocks[tag+'_pct']=block[1:]
        params['m_'+tag]=val.sum()**2/(val@val)
    output("1C_weights",blocks)
    output("1_settings",[params])
    print(params)
    z=np.linspace(0,1,1001)
    curves=dict(abundance=z)
    details=[]
    for label,text in models:
        p,m,phi=[num[label+'_'+k][idx] for k in ('p','mu','phi')]
        curves[label]=p+(1-p)*betainc(m*phi,(1-m)*phi,z)
        details.append(dict(model=label,description=text,p_zero=p,mu_positive=m,precision=phi))
    output("1D_cdf",curves)
    output("1D_parameters",details)

def panels():
    df=pd.read_csv(D/'simulation/test.csv')
    m=df[(df.serie=='M')&(df.k==7)].groupby('fold').mean(numeric_only=True)
    assert len(m)==32
    rows=[]
    for panel,model in [('A','B_LOCAL'),('B','BM_LOCAL')]:
        u=100*(m[model]/m.B_GLOBAL-1)
        v=100*(m[model]/m.BM_GLOBAL-1)
        for k in m.index:
            rows.append(dict(panel=panel,simulation=k,model=model,local_score=m[model][k],
                             global_AR=m.B_GLOBAL[k],global_ARMA=m.BM_GLOBAL[k],x_pct=u[k],y_pct=v[k],
                             upper_left=int((u[k]<0)&(v[k]>0))))
    output("2_points",rows)

def contrasts():
    x=pd.read_csv(D/'tables/series.csv')
    x=x[(x.k==7)&(x['sub']=='all')]
    details=[]; summary=[]
    for h in [1,3,7]:
        for j,(a,b,label) in enumerate(pairs):
            v=x[(x['first']==a)&(x['second']==b)&(x.h==h)]
            assert len(v)==v.serie.nunique()==45
            lo,med,hi=np.quantile(v.pct,[.25,.50,.75])
            fields=dict(days=h,row=j+1,first=a,second=b,comparison=label)
            summary.append(dict(**fields,n=len(v),q25=lo,median=med,q75=hi))
            details.extend(dict(**fields,series=s,change_pct=p) for s,p in zip(v.serie,v.pct))
    output("3_series",details)
    output("3_summary",summary)


example()
panels()
contrasts()
