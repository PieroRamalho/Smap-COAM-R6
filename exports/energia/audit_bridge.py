"""Independent reconstruction of the observed-origin comparison tables."""
from pathlib import Path
from zipfile import ZipFile
import csv,io
from math import isclose,fsum
import numpy as np
from hashlib import sha256
from statistics import median
from collections import defaultdict
D=Path(__file__).resolve().parents[1]/'ponte'
C=D.parents[1]/'entrega'/'codigo'
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def key(r):
    return (r['serie'],int(r['fold']),int(r['rep']),int(float(r.get('day',r.get('origin')))))
def dataset(it,j='J',t='T',y='y'):
    out={}
    for r in it:
        k=key(r)
        assert k not in out and k[1]+1==k[2]
        out[k]=(float(r[y]),float(r[j]),float(r[t]))
    return out
def verify(a,b):
    assert a.keys()==b.keys()
    assert np.allclose([a[k] for k in a],[b[k] for k in a],rtol=0,atol=1e-13)
A={}
with ZipFile(D/'history.zip') as z:
    raw=lambda n:csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8-sig'))
    old=(r for n in z.namelist() if '/reajuste-v1/' in n and '_X_' in n and n.endswith('.csv') for r in raw(n))
    A['older']=dataset(old,'TIMESTATE_zib','TIME_zib','target')
    for label,src in [('fold','nested'),('calendar','shared')]:
        A[label]=dataset(raw('frentes/bibliografia/e-por-dobra-v1/origens-comuns.csv'),'TIMESTATE_zib_'+src,'TIME_zib_'+src,'target_'+src)
verify(A['older'],dataset(rows(D/'older_matched.csv')))
A['new']=dataset((r for r in rows(C/'micro/test.csv') if r['k']=='7' and r['h']=='1'),'Z_TS','Z_TIME')
A['new_grid']=dataset(rows(D/'new_grid_matched.csv'))
for p in D.glob('*_pred.csv'):
    label=p.stem[:-5]
    if label[0]=='h' and label[1].isdigit():continue
    if label=='time':
        A[label]={}; A['timeBoth']={}
        for r in rows(p):
            k=key(r)
            y,j,t=float(r['y']),A['new'][k][1],float(r['T'])
            A[label][k]=y,j,t
            A['timeBoth'][k]=y,t if r['Jtake']=='True' else j,t
    else:A[label]=dataset(rows(p))
if (D/'eps_grid.csv').exists(): A['eps_grid']=dataset(rows(D/'eps_grid.csv'))
for label in A:
    keys=A[label].keys()&A['new'].keys()
    assert all(abs(A[label][k][0]-A['new'][k][0])<1e-12 for k in keys)
    if label in ['clip','eps','ma','new_grid','eps_grid','time','timeBoth']:assert A[label].keys()==A['new'].keys()
def summary(arm,keys):
    vals=defaultdict(list)
    for k in keys:vals[k[0]].append(A[arm][k][1:])
    return {s:tuple(fsum(a)/len(a) for a in zip(*v)) for s,v in vals.items()}
def calc(arm,keys,summ,whitelist):
    mean=lambda vals:fsum(vals)/len(vals)
    v=[100*(j/t-1) for s,(j,t) in summ.items() if t>0 and s in whitelist]
    jj,tt=(mean([A[arm][k][i] for k in keys]) for i in (1,2))
    q1,q3=np.percentile(v,[25,75])
    return dict(n=len(keys),folds=len({k[:2] for k in keys}),den=len(v),win=sum(x<0 for x in v),tie=sum(x==0 for x in v),median=median(v),q1=q1,q3=q3,J=jj,T=tt,pooled=100*(jj/tt-1),Jseries=mean([j for j,t in summ.values()]),Tseries=mean([t for j,t in summ.values()]))
sets=defaultdict(list)
for r in rows(D/'comparisons.csv'):
    sets[r['set']+(r['arm'] if r['set']=='own' else '')].append(r)
N=0;err=0
for name,group in sets.items():
    arms=[r['arm'] for r in group]
    keys=set.intersection(*(set(A[arm]) for arm in arms))
    summaries={a:summary(a,keys) for a in arms}
    valid=set.intersection(*[{k for k,(j,t) in v.items() if t>0} for v in summaries.values()])
    for r in group:
        arm=r['arm'];s=summaries[arm]
        computed=calc(arm,keys,s,set(s) if name=='oldnew_all' else valid)
        for field,val in computed.items():
            delta=abs(float(r[field])-val)
            if delta>1e-9:print('CHECK',name,arm,field,val,r[field])
            err=max(err,delta)
        N+=1
print('comparisons',N,'max error',err,flush=True)
for arms in [('older','new_grid','new'), ('older','eps_grid','new_grid','eps','new'),('new','clip','eps','ma','time','timeBoth')]:
    arms=[a for a in arms if a in A]
    keys=set.intersection(*(set(A[a]) for a in arms))
    summaries={a:summary(a,keys) for a in arms}
    valid=set.intersection(*[{k for k,(j,t) in v.items() if t>0} for v in summaries.values()])
    print('Common',len(keys),len(valid))
    for arm,s in summaries.items():
        vals=calc(arm,keys,s,valid)
        print(arm,vals['median'],vals['win'],vals['J'],vals['T'])
    if 'ma' in arms:
        v=[100*(summaries['ma'][s][0]/summaries['eps'][s][0]-1) for s in valid]
        print('Jr vs J eps',median(v),sum(x<0 for x in v))
print('comparisons.csv',sha256((D/'comparisons.csv').read_bytes()).hexdigest())
assert err<1.e-9
for lab,keys in [('older',A['older'].keys()),('older',A['older'].keys()&A['new'].keys()),('new',A['new'].keys()&A['older'].keys())]:
    s=summary(lab,keys)
    print(lab,len(keys),len(s),'undefined',[k for k,v in s.items() if v[1]==0])
for label in ['ma','clip','eps']:
    choices=list(rows(D/(label+'_choices.csv')))
    assert all(float(r['lam'])==0 for r in choices)
    print(label,'choices',len(choices),'global optimiser flags',sum(int(r['validopt'])!=1 or int(r['testopt'])!=1 for r in choices))
from scipy.special import betaincinv
total=0
delta=0
for folder in (C/'micro').glob('*_1_7'):
    test=list(rows(folder/'test.csv'))
    arr=np.load(folder/'forecast.npz')
    level=np.arange(1,40,dtype=float)/40
    for i,c in enumerate(['Z_TS','Z_TIME'],1):
        p,m,phi=[arr[c+'_'+k] for k in ['p','mu','phi']]
        y=np.array([float(r['y']) for r in test])
        q=np.zeros((len(test),len(level)))
        u,j=np.where(p[:,None]<level)
        q[u,j]=betaincinv(m[u]*phi[u],(1-m[u])*phi[u],(level[j]-p[u])/(1-p[u]))
        score=np.mean((np.sign(y[:,None]-q)+2*level-1)*(y[:,None]-q),axis=1)
        recorded=np.array([A['new_grid'][key(r)][i] for r in test])
        delta=max(delta,np.max(np.abs(score-recorded)));total+=len(test)
assert total==2*len(A['new_grid'])==2*len(A['new']) and delta<1e-12,(total,delta)
print('S39 checks',total,delta)
# The representation of zeros at three and seven days, rebuilt without pandas.
stored={(r['h'],r['setting'],r['contrast']):r for r in rows(D.parent/'diagnosticos'/'limites_longer.csv')}
worst=0
for h in ('3','7'):
    for contrast,first,second,files in [('JT','Z_TS','Z_TIME',('eps','presence')),('JrTr','ZM_TS','ZM_TIME',('ma','presence_ma'))]:
        sets={'main':dataset((r for r in rows(C/'micro/test.csv') if r['k']=='7' and r['h']==h),first,second)}
        for setting,name in zip(('alt','ind'),files):
            sets[setting]=dataset(rows(D/f'h{h}_{name}_pred.csv'))
            assert sets[setting].keys()==sets['main'].keys()
            assert all(sets[setting][k][0]==sets['main'][k][0] for k in sets['main'])
        for setting,values in sets.items():
            losses=defaultdict(list)
            for k,v in values.items():losses[k[0]].append(v[1:])
            change=[100*(fsum(a for a,_ in v)/fsum(b for _,b in v)-1) for v in losses.values()]
            r=stored[h,setting,contrast]
            assert len(change)==45 and sum(x<0 for x in change)==float(r['wins'])
            worst=max(worst,abs(median(change)-float(r['median'])))
assert worst<1e-9
print('Longer horizons',len(stored),'contrasts, largest difference in a median',worst)
