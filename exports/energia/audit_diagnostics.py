"""Read-only independent cross-check of the additional diagnostics."""
from pathlib import Path
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
import re,csv
from hashlib import sha256
from collections import defaultdict
from math import fsum
import numpy as np
from scipy.special import expit,logit,betaincc,betaln
from scipy.integrate import quad_vec
R=Path(__file__).resolve().parents[1]
C=R.parent/'entrega'/'codigo'
O=R/'diagnosticos'
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def check(x,y,eps=1e-10):
    delta=np.max(np.abs(np.asarray(x,dtype=float)-np.asarray(y,dtype=float)))
    assert delta<eps,(x,y,delta)
    return delta
macros=dict(re.findall(r'\\newcommand\{\\([A-Za-z]+)\}\{([^}]+)\}',(R/'artigo'/'numbers.tex').read_text(encoding='utf8')))
def macro(key,expected):
    assert macros[key]==str(expected),(key,macros[key],expected)
def monthly():
    y={}
    labels=('B_LOCAL','B_TS','BM_LOCAL','BM_TS','classical')
    for d in rows(C/'energy_v2/monthly_1/test.csv'):
        k=d['date'][:7]
        assert k not in y
        y[k]=d
    ref={}
    for row in rows(C/'ribeiro/forecasts.csv'):
        if row['family']=='BARMA' and row['q']=='1':
            k=row['month']
            assert k not in ref
            ref[k]=float(row['crps'])
            check(row['y'],y[k]['y'],1e-14)
    assert len(y)==93 and y.keys()==ref.keys()
    crps={a:100*fsum(float(r[a]) for r in y.values())/len(y) for a in labels}
    low=min(crps.values())
    assert crps['B_TS']==crps['B_LOCAL']==low
    seasonal=100*fsum(ref.values())/len(y)
    macro('betaPp',f'{seasonal:.3f}')
    macro('smapPp',f'{low:.3f}')
    macro('seasonDiff',f'{low-seasonal:.3f}')
    macro('seasonGain',f'{100*(low-seasonal)/low:.2f}')
    print('monthly',len(y),'seasonal',seasonal,'direct',crps,'reduction',100*(low-seasonal)/low,flush=True)

def boot():
    key=lambda row:(row['serie'],int(row['fold']),int(row['h']))
    obs=lambda row:(*key(row),int(row['rep']),int(row['day']))
    chosen=defaultdict(dict)
    for r in rows(C/'micro/choices.csv'):
        if r['k']=='7' and r['model'] in ('Z_TS','B_TS'):
            chosen[key(r)][r['model']]=float(r['val'])
    assert len(chosen)==1068
    classif={k:min((v,m) for m,v in r.items())[1] for k,r in chosen.items()}
    refs={obs(r):r for r in rows(C/'comparadores/results/scores.csv')}
    hist={obs(r):r for r in rows(C/'tables/unpenalised.csv')}
    assert refs.keys()==hist.keys() and len(refs)==40048
    reported={(r['first'],r['second'],int(r['h'])):r for r in rows(O/'intervals.csv')}
    assert len(reported)==60
    pairs=sorted({k[:2] for k in reported})
    series=sorted({k[0] for k in hist})
    group=sorted({k[0][:2] for k in hist})
    assert len(pairs)==20 and len(series)==45 and len(group)==6
    cols=sorted({k for pair in pairs for k in pair})
    bygroup=[group.index(s[:2]) for s in series]
    choices=[classif[k] for k in classif]
    volume=np.zeros((45,3,8),dtype=int)
    losses=np.zeros((*volume.shape,len(cols)))
    for r in rows(C/'micro/test.csv'):
        if r['k']!='7':continue
        s,fold,h,rep,day=obs(r)
        assert fold==rep-1
        ref=refs.pop(obs(r));saved=hist.pop(obs(r))
        assert float(ref['y'])==float(saved['y'])==float(r['y'])
        win=classif[key(r)]
        assert saved['model']==win and float(saved['FREE'])==float(r[win])
        i=series.index(s);j=(1,3,7).index(h)
        volume[i,j,rep-1]+=1
        losses[i,j,rep-1]+=np.array([float(r[win] if name=='FREE' else (r[name] if name in r else ref[name])) for name in cols])
    assert not refs and not hist
    rng=np.random.default_rng(18122027)
    draws=[]
    for treatment in group:
        draws.append(rng.multinomial(8,[.125]*8,size=9999))
    weighted=np.array(draws)[:, :, :]
    assert np.all(weighted.sum(axis=2)==8)
    medians=[];wins=[];used=0
    num=[cols.index(p[0]) for p in pairs];den=[cols.index(p[1]) for p in pairs]
    for left in range(0,9999,100):
        w=weighted[bygroup,left:left+100]
        if left==0:w=np.concatenate((np.ones((45,1,8),int),w),axis=1)
        sizes=np.einsum('sbr,shr->bsh',w,volume)
        good=(sizes>0).all(axis=(1,2))
        used+=good.sum()
        total=np.einsum('sbr,shrm->bshm',w[:,good],losses)
        means=total/sizes[good,:,:,None]
        contrast=100*(means[:,:,:,num]-means[:,:,:,den])/means[:,:,:,den]
        if left==0:wins=(contrast[0]<0).sum(axis=0)
        medians.append(np.median(contrast,axis=1))
    medians=np.concatenate(medians)
    macro('drawsUsed',f'{used-1:,}')
    ci=np.percentile(medians[1:],[2.5,97.5],axis=0,method='linear')
    err=0.
    for k,r in reported.items():
        i=pairs.index(k[:2]);j=(1,3,7).index(k[2])
        assert int(r['wins'])==wins[j,i]
        err=max(err,check([r[q] for q in ('median','lo','hi')],[medians[0,j,i],*ci[:,j,i]]))
    print('bootstrap',volume.sum(), 'origins',len(reported),'contrasts', used-1,'draws', 'max pp error',err, 'empty series/h/rep cells',int((volume==0).sum()),flush=True)

def truth(i):
    rng=np.random.default_rng(18122026+2000+i)
    level=lambda z:-2.9+2*expit(3*(z+2.0))
    current=previous=level(-1.9)+rng.normal(0,.4)
    out={}
    for d in range(-30,110):
        offset=level(current)
        eta=offset+.4*(current-offset)+.1*(previous-offset)
        m=expit(eta);pc=expit(-2.-.35*(current+1.9))
        y=0. if rng.random()<pc else rng.beta(m*60,(1-m)*60)
        if d>=2 and d%2==0:out[d]=(pc,m,y)
        previous,current=current,logit(np.clip(y,1.e-5,1-1.e-5))
    return out

def simulation():
    model=['Z_GLOBAL','Z_TIME','Z_LOCAL','Z_TS']
    report=list(rows(O/'lawS.csv'))
    assert len(report)==32
    params=np.empty((32,5,3,54));obs=np.empty((32,54))
    score=np.empty((32,5,54));H=np.empty((32,4));day=np.empty((32,54))
    for i in range(32):
        f=C/'simulation'/f'S_{i}_7'
        expected=truth(i)
        test=list(rows(f/'test.csv'))
        assert len(test)==54 and int(report[i]['panel'])==i
        forecast=np.load(f/'forecast.npz')
        for j,r in enumerate(test):
            d=int(r['day']);day[i,j]=d
            p,m,y=expected[d]
            check((r['true_p'],r['true_mu'],r['y']),(p,m,y),1e-14)
            params[i,4,:,j]=p,m,60.
            obs[i,j]=y
            score[i,:,j]=[float(r[k]) for k in model+['oracle']]
        candidates=[r for r in rows(f/'validation.csv') if r['family']=='Z' and float(r['lam'])==0.]
        choices={r['model']:r for r in rows(f/'choices.csv')}
        for n,name in enumerate(model):
            item=choices[name]
            if name=='Z_GLOBAL':valid=[r for r in candidates if float(r['H'])==float(r['theta'])==0.]
            elif name=='Z_TIME':valid=[r for r in candidates if float(r['theta'])==0.]
            elif name=='Z_LOCAL':valid=[r for r in candidates if float(r['H'])==0.]
            else:valid=candidates
            val=min(float(r['CRPS']) for r in valid)
            assert val==float(item['val'])==float(report[i][name+'_val'])
            assert item['validopt']==item['testopt']=='1'
            H[i,n]=float(item['H'])
            check(score[i,n].mean(),report[i][name],1e-14)
            params[i,n]=np.array([forecast[name+'_'+k] for k in ('p','mu','phi')])
            check(int(item['short']),sum(forecast[name+'_short']))
            if i==10:
                macro('s'+['G','T','L','J'][n]+'val',f'{val:.6f}')
                if n==3:macro('sTheta',format(float(item['theta']),'.3f'))
                if n==2:macro('sThetaL',format(float(item['theta']),'.1f'))
    p=params[:,:,0];m=params[:,:,1];phi=params[:,:,2];y=obs[:,None,:]
    a=m*phi;b=phi-a
    beta=y*(1-2*betaincc(a,b,y))+m*(2*betaincc(a+1,b,y)-1)-2*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/phi
    recomputed=p*y+(1-p)*beta-p*(1-p)*m+2*p*(1-p)*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/phi
    print('S forecast errors',check(score,recomputed,1e-11),flush=True)
    def integrate(u):
        surv=(1-p)*betaincc(a,b,u**8)
        return ((surv[:,:4]-surv[:,4:])**2).mean(axis=2)*(8*u**7)
    risk,error=quad_vec(integrate,0.,1.,epsabs=1e-12,epsrel=1e-10,workers=1,norm='max')
    reported=np.array([[float(row[k+'_risk']) for k in model] for row in report])
    print('S independent adaptive quadrature',error,'max diff',check(risk,reported,2.e-10))
    oracle=score[:,4].mean()
    percent=100*(score[:,:4].mean(axis=(0,2))/oracle-1)
    paper=next(row for row in (R/'artigo/laws.tex').read_text(encoding='utf8').splitlines() if row.startswith('S & '))
    expected=np.array([float(c) for c in paper.split('&')[2:6]])
    check(expected,percent,.00501)
    print('S oracle',oracle,'percent excess',percent)
    for n,m0,tag in [(1,0,'Time'),(3,2,'Joint')]:
        loss=score[:,n]-score[:,m0]
        v=loss.mean(axis=1);big=int(v.argmax())
        assert big==10
        v0=risk[:,n]-risk[:,m0]
        loo=[np.delete(v,i).mean() for i in range(32)]
        diffs=[min(loo),max(loo),v.mean(),v0.mean()]
        for key,val in zip(('Low','High','Diff','RiskDiff'),diffs):
            macro('s'+tag+key,f'{1e4*val:.2f}')
        macro('s'+tag+'Share',f'{100*v[big]/v.sum():.1f}')
        macro('s'+tag+'Risk',f'{100*v0[big]/v0.sum():.1f}')
        macro('s'+tag+'Count',int(sum(H[:,n]>0)))
        j=loss[big].argmax()
        print('S',tag,'temporal selections',int(sum(H[:,n]>0)),'net shares %',100*v[big]/v.sum(),100*v0[big]/v0.sum(),'loo and mean',diffs,'peak day and share',day[big,j],100*loss[big,j]/loss.sum())
        if tag=='Joint':
            macro('sPanel',big);macro('sDay',int(day[big,j]))
            for key,val in zip(('Obs','Jmean','Lmean','True','MassJ','MassL','MassTrue'),(obs[big,j],*m[big,[3,2,4],j],*p[big,[3,2,4],j])):
                macro('s'+key,f'{val:.3f}')
    print('S diagnostic macros verified.')
if __name__=='__main__':
    for p in [R/'diagnosticos.py',O/'intervals.csv',O/'lawS.csv',O/'monthly.csv']:
        print(p.name,sha256(p.read_bytes()).hexdigest())
    monthly();boot();simulation()

