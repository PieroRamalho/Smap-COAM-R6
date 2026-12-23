"""Diagnostics following the December reading, calculated from archived forecasts."""
from pathlib import Path
import os
import json
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
import numpy as np
import pandas as pd
from scipy.special import betainc,roots_legendre
d=Path(__file__).resolve().parent
c=d.parent/'entrega'/'codigo'
a=d/'artigo';s=d/'suplemento'
out=d/'diagnosticos'; out.mkdir(exist_ok=True)
def read(p):return pd.read_csv(c/p,float_precision='round_trip')
nums={}
def write(p,lines):p.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def lawS():
    fields=['Z_GLOBAL','Z_TIME','Z_LOCAL','Z_TS']
    allrows=[]
    for i in range(32):
        f=Path('simulation')/f'S_{i}_7'
        t=read(f/'test.csv')
        assert len(t)==54 and (t.fold==i).all()
        choices=read(f/'choices.csv').set_index('model').loc[fields]
        assert (choices[['validopt','testopt']]==1).all(axis=None)
        assert choices.loc['Z_TIME','val']<=choices.loc['Z_GLOBAL','val'] and choices.loc['Z_TS','val']<=choices.loc['Z_LOCAL','val']
        z=np.load(c/f/'forecast.npz')
        r={'panel':i,'oracle':t.oracle.mean(),'positives':sum(t.y>0)}
        for n in fields:
            r[n]=t[n].mean()
            for col in ('H','theta','short','val','m'):r[n+'_'+col]=choices.loc[n,col]
        for order in (256,512):
            v,w=roots_legendre(order)
            u=(v+1)/2
            q=np.sin(np.pi/2*u)**4
            w=w*np.pi*np.sin(np.pi/2*u)**3*np.cos(np.pi/2*u)
            assert abs(w.sum()-1)<1e-10
            def F(pi,m,h):return pi[:,None]+(1-pi[:,None])*betainc((m*h)[:,None],((1-m)*h)[:,None],q)
            truth=F(t.true_p.to_numpy(),t.true_mu.to_numpy(),60)
            for n in fields:
                risk=((truth-F(*(z[n+'_'+k] for k in ('p','mu','phi'))))**2)@w
                if order==512:r[n+'_error']=abs(r[n+'_risk']-risk.mean())
                r[n+'_risk']=risk.mean()
        j=(t.Z_TS-t.Z_LOCAL).idxmax()
        r.update(day=t.day[j],meanL=z['Z_LOCAL_mu'][j],meanJ=z['Z_TS_mu'][j],obs=t.y[j],true_mean=t.true_mu[j],
                 vpos=z['Z_TS_short'][j],massJ=z['Z_TS_p'][j],massL=z['Z_LOCAL_p'][j],massTrue=t.true_p[j])
        allrows.append(r)
    p=pd.DataFrame(allrows)
    p.to_csv(out/'lawS.csv',index=False)
    print('risk error',p.filter(like='_error').max().max())
    for code,x,y in [('Time','Z_TIME','Z_GLOBAL'),('Joint','Z_TS','Z_LOCAL')]:
        v=p[x]-p[y];big=int(v.idxmax())
        v0=p[x+'_risk']-p[y+'_risk']
        assert big==10 and not p.vpos[big]
        prefix='s'+code
        nums[prefix+'Count']=int((p[x+'_H']>0).sum())
        nums[prefix+'Share']=f'{100*v[big]/v.sum():.1f}'
        nums[prefix+'Risk']=f'{100*v0[big]/v0.sum():.1f}'
        leave=(v.sum()-v)/31
        for key,num in [('Low',leave.min()),('High',leave.max()),('Diff',v.mean()),('RiskDiff',v0.mean())]:
            nums[prefix+key]=f'{1e4*num:.2f}'
    r=p.iloc[10]
    for k,col,fmt in [('Panel','panel','.0f'),('Day','day','.0f'),('Jmean','meanJ','.3f'),('Lmean','meanL','.3f'),('Obs','obs','.3f'),('Theta','Z_TS_theta','.3f'),('ThetaL','Z_LOCAL_theta','.1f'),('Lval','Z_LOCAL_val','.6f'),('Jval','Z_TS_val','.6f'),('Tval','Z_TIME_val','.6f'),('Gval','Z_GLOBAL_val','.6f'),('True','true_mean','.3f'),('MassL','massL','.3f'),('MassJ','massJ','.3f'),('MassTrue','massTrue','.3f')]:
        nums['s'+k]=format(r[col],fmt)
    print('S diagnostics',nums)
def monthly():
    m=read('energy_v2/test.csv').query('serie=="monthly"').copy()
    m['month']=m.date.str[:7]
    z=read('ribeiro/forecasts.csv').query('family=="BARMA" and q==1')
    match=m.merge(z[['month','y','crps']],on='month',validate='1:1')
    assert len(match)==93 and np.allclose(match.y_x,match.y_y,atol=1.e-14,rtol=0)
    sm=m[['B_LOCAL','B_TS','BM_LOCAL','BM_TS','classical']].mean()
    assert sm.min()==sm.B_LOCAL==sm.B_TS
    for k,val in [('betaPp',100*z.crps.mean()),('smapPp',100*sm.min()),('seasonDiff',100*(sm.min()-z.crps.mean()))]:
        nums[k]=f'{val:.3f}'
    nums['seasonGain']=f'{100*(1-z.crps.mean()/sm.min()):.2f}'
    match[['month','y_x','crps','B_LOCAL','B_TS','classical']].to_csv(out/'monthly.csv',index=False)
    print('grid',read('tables/grid_diagnosis.csv').head(1).to_string(index=False))
def intervals():
    key=['serie','fold','h','k','rep','day','y']
    z=read('micro/test.csv').query('k==7').merge(read('tables/unpenalised.csv')[key+['FREE']],on=key,validate='1:1').merge(read('comparadores/results/scores.csv').drop(columns=['E','tau']),on=key,validate='1:1')
    assert len(z)==len(read('comparadores/results/scores.csv'))
    z['treat']=z.serie.str[:2]
    assert z.treat.nunique()==6 and z.serie.nunique()==45
    bench='PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM'.split()
    pairs=[('Z_TIME','Z_GLOBAL'),('Z_LOCAL','Z_GLOBAL'),('Z_TS','Z_TIME'),('ZM_GLOBAL','Z_GLOBAL'),('Z_LOCAL','ZM_GLOBAL'),('ZM_LOCAL','Z_LOCAL'),('ZM_TS','Z_TS'),('ZM_TS','ZM_TIME'),('ZM_LOCAL','ZM_GLOBAL')]+[('FREE',v) for v in bench]
    settings=json.loads((c/'experiment-settings.json').read_text(encoding='utf8'))['microbiome']['sensitivity']
    B=settings['bootstrap_draws']
    rng=np.random.default_rng(settings['bootstrap_seed'])
    groups=sorted(z.treat.unique())
    counts=rng.multinomial(8,[1/8]*8,size=(6,B))
    assert set(z.rep)==set(range(1,9))
    weights=np.vstack([np.ones((1,48),int),counts.transpose(1,0,2).reshape(B,-1)])
    block=pd.MultiIndex.from_product([groups,range(1,9)],names=['treat','rep'])
    index=pd.MultiIndex.from_product([sorted(z.serie.unique()),[1,3,7]],names=['serie','h'])
    q=z.groupby(['serie','h','treat','rep'])
    def values(v):
        return v.unstack(['treat','rep']).reindex(index=index,columns=block).fillna(0).to_numpy()
    den=weights@values(q.size()).T
    ok=(den>0).all(1)
    assert ok[0]
    nums['drawsUsed']=f'{ok.sum()-1:,}'
    print('draws',ok.sum()-1)
    pairs_out=[]
    cache={}
    def loss(n):
        if n not in cache:cache[n]=(weights[ok]@values(q[n].sum()).T).reshape(-1,45,3)
        return cache[n]
    for x,y in pairs:
        assert (loss(y)>0).all()
        v=100*(loss(x)/loss(y)-1)
        med=np.median(v,axis=1)
        ci=np.quantile(med[1:],[.025,.975],axis=0)
        for j,h in enumerate((1,3,7)):
            pairs_out.append([x,y,h,med[0,j],int((v[0,:,j]<0).sum()),*ci[:,j]])
        if x=='FREE':del cache[y]
    outdf=pd.DataFrame(pairs_out,columns='first second h median wins lo hi'.split())
    outdf.to_csv(out/'intervals.csv',index=False)
    print(outdf.query('first=="ZM_TS"').round(2).to_string(index=False))
    for file,keys in [('micro_contrasts',pairs[:9]),('benchmarks',pairs[9:])]:
        rows=(c.parent/'artigo'/(file+'.tex')).read_text(encoding='utf8').strip().splitlines()
        final=[]
        for row,(x,y) in zip(rows,keys,strict=True):
            cols=[v.strip() for v in row.removesuffix('\\\\').split('&')]
            r=[cols[0]]
            for j,h in enumerate([1,3,7]):
                w=outdf.query('first==@x and second==@y and h==@h').iloc[0]
                assert abs(float(cols[2*j+1].strip('$'))-w['median'])<.00501 and int(cols[2*j+2])==w.wins
                r.extend(["$"+format(w['median'],'+.2f')+"$",f"$[{w.lo:.1f},{w.hi:.1f}]$",str(w.wins)])
            final.append(' & '.join(r)+r' \\')
        write(a/(file+'.tex'),final)
if __name__=='__main__':
    lawS()
    monthly()
    intervals()
    lines=[rf'\newcommand{{\{n}}}{{{v}}}' for n,v in nums.items()]
    for f in (a,s):
        source=c.parent/f.name/'numbers.tex'
        write(f/'numbers.tex',[source.read_text(encoding='utf8').strip(),*lines])

