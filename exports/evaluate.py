"""Paired contrasts for the registered hypotheses and the new MA axis."""
from design import *
from scipy.special import betaincinv,roots_legendre
from scipy.stats import wilcoxon,t as Student
from math import ceil
import json
O=D/'tables';O.mkdir(exist_ok=True)
REFS='PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM'.split()
KEY='serie fold h k rep day'.split()
def read(p):return pd.read_csv(p,float_precision='round_trip')
def signed(a):
    if not np.any(np.asarray(a)!=0):return 1.
    return float(wilcoxon(a,alternative='two-sided').pvalue)
def dm(block,a,b,h):
    delta=(block[a]-block[b]).to_numpy()
    n=len(delta);u=delta-delta.mean()
    if n<8 or not np.ptp(delta):return np.nan
    h0=ceil(h/2);lrv=u@u/n
    for j in range(1,h0):
        idx=pd.MultiIndex.from_frame(block[['rep','day']])
        ix=idx.get_indexer(pd.MultiIndex.from_arrays([block.rep,block.day-2*j]))
        good=ix>=0
        lrv+=2*(1-j/h0)*(u[good]@u[ix[good]])/n
    if lrv<=0:return np.nan
    fac=np.sqrt((n+1-2*h0+h0*(h0-1)/n)/n)
    return 2*Student.sf(abs(delta.mean())/np.sqrt(lrv/n)*fac,n-1)
def micro(include=True):
    a=read(D/'micro/test.csv')
    assert not a.duplicated(KEY).any()
    f=read(D/'folds.csv')
    good=f[(f.ncand>0)&(f.test>0)]
    assert len(a)==good.test.sum()
    if include:
        b=read(D/'comparadores/results/scores.csv')
        assert (a.k==7).sum()==len(b)
        a=a.merge(b[KEY+['y']+REFS],on=KEY+['y'],how='left',validate='1:1')
        assert a.loc[a.k==7,REFS].notna().all().all()
    g=meta.set_index('serie').copy()
    g['zeros']=pd.Series({n:np.sum(y==0)/np.isfinite(y).sum() for n,y in data().items()})
    g.to_csv(O/'strata.csv')
    rows=[];raw=[];hyp={}
    def pair(k,h,x,y,sub='all'):
        block=a[(a.k==k)&(a.h==h)]
        if sub!='all':
            cond={'many':g.zeros>.3,'few':g.zeros<=.3,'C':g.conjunto=='C'}[sub]
            block=block[block.serie.isin(g.index[cond])]
        assert block[[x,y]].notna().all().all()
        grouped=block.groupby('serie')
        rel=100*(grouped[x].mean()/grouped[y].mean()-1)
        p=pd.Series({n:dm(z,x,y,h) for n,z in grouped})
        r=dict(k=k,h=h,first=x,second=y,sub=sub,n=len(block),nseries=len(rel),
            pct=float(rel.median()),p=signed(rel),win=(rel<0).sum(),tie=(rel==0).sum(),loss=(rel>0).sum(),
            good=((rel<0)&(p<.05)).sum(),bad=((rel>0)&(p<.05)).sum(),undef=p.isna().sum())
        for n,v in rel.items():raw.append([k,h,x,y,sub,n,v,p[n]])
        rows.append(r)
        return r,rel
    one={};cov=[]
    for k in [7,3]:
        for h in ([1,3,7] if k==7 else [1,3]):
            one[k,h]=pair(k,h,'B_ANCHOR','B_TS')
            if k==3:continue
            group=a[(a.k==k)&(a.h==h)]
            series=group.groupby('serie').cover.mean()*100
            assert len(series)==45
            cov.append(dict(h=h,med=series.median(),q1=series.quantile(.25),q3=series.quantile(.75),
                            n=len(group),mean=group.cover.mean()*100))
            pool=[('Z_TIME','Z_GLOBAL'),('Z_LOCAL','Z_GLOBAL'),('Z_TS','Z_TIME'),('Z_ANCHOR','Z_TS'),
                  ('ZM_GLOBAL','Z_GLOBAL'),('Z_LOCAL','ZM_GLOBAL'),('ZM_LOCAL','Z_LOCAL'),
                  ('ZM_TIME','ZM_GLOBAL'),('ZM_TS','ZM_TIME'),('ZM_TS','Z_TS'),('ZM_LOCAL','ZM_GLOBAL'),
                  ('ZM_ANCHOR','ZM_TS'),('Z_ANCHOR','B_ANCHOR'),('SELECT','Z_TS')]
            if include:pool+=[('SELECT',ref) for ref in REFS]+[('ZM_TS','SMAP'),('Z_TS','SMAP'),('Z_GLOBAL','SMAPLIN'),('B_GLOBAL','SMAPLIN'),('SMAP','SMAPLIN')]
            for x,y in pool:pair(k,h,x,y)
    hyp['H1a']=all(one[7,h][0]['pct']<=.5 for h in (1,3,7))
    v=one[3,1][0];hyp['H1b']=v['pct']<=-1 and v['p']<.05
    large=one[7,1][1];small=one[3,1][1]
    assert large.index.equals(small.index) and len(large)==45
    gain=int((small<large).sum())
    hyp['H1c']=gain>len(small)/2
    zhi=pair(7,1,'Z_ANCHOR','B_ANCHOR','many')[0];zlo=pair(7,1,'Z_ANCHOR','B_ANCHOR','few')[0]
    hyp['H2']=zhi['pct']<=-3 and zhi['p']<.05 and abs(zlo['pct'])<=2
    if include:
        cmp=[r for r in rows if r['first']=='SELECT' and r['second'] in REFS and r['h'] in (1,3)]
        assert len(cmp)==22
        hyp['H3']=all(v['pct']<0 and v['p']<.05 and v['nseries']==45 for v in cmp)
    h4=next(r for r in rows if r['h']==1 and r['first']=='Z_TS' and r['second']=='Z_TIME')
    co=pair(7,1,'Z_TS','Z_TIME','C')[0]
    hyp['H4']=h4['pct']<=-2 and h4['good']>=15 and co['pct']<0
    hyp['H5']=all(85<=r['med']<=95 for r in cov[:2])
    pd.DataFrame(cov).to_csv(O/'coverage.csv',index=False)
    pd.DataFrame(rows).to_csv(O/'contrasts.csv',index=False)
    pd.DataFrame(raw,columns='k h first second sub serie pct dm'.split()).to_csv(O/'series.csv',index=False)
    results={n:bool(v) for n,v in hyp.items()};results['H1c_gain']=gain
    (O/'hypotheses.json').write_text(json.dumps(results,indent=2))
    sel=read(D/'micro/choices.csv')
    s=sel[sel.k==7].merge(good[['serie','fold','h','k','maxE','simplexE','simplexTau']],on=KEY[:4],validate='many_to_one')
    s['at_bound']=s.E==s.maxE;s['at20']=s.E==20;s['long_delay']=s.tau>1
    s['theta_pos']=s.theta>0;s['theta_bound']=s.theta==10
    s['same_simplex']=(s.E==s.simplexE)&(s.tau==s.simplexTau)
    s['pos_penalty']=s.lam>0
    summary=s.groupby(['model','h']).agg(n=('serie','size'),emax=('E','max'),emed=('E','median'),
        edge=('at_bound','sum'),at20=('at20','sum'),lag=('long_delay','sum'),state=('theta_pos','sum'),
        ceiling=('theta_bound','sum'),theta=('theta','median'),support=('m','median'),equal=('same_simplex','sum'),
        fallback=('fallback','sum'),short=('short','sum'),converged=('testopt','sum'),penalty=('pos_penalty','sum'))
    summary.to_csv(O/'selection.csv')
    s=s[s.model=='Z_TS'].copy()
    s['big']=s.E>=5
    z=a.query('k==7').merge(s[['serie','fold','h','big','m']],on=['serie','fold','h'])
    strata=z.groupby(['h','big']).agg(n=('y','size'),m=('m','median'),ts=('Z_TS','mean'),anc=('Z_ANCHOR','mean'))
    strata['change']=100*(strata.anc/strata.ts-1)
    strata.to_csv(O/'largeE.csv')
    print(results,flush=True)
def grid():
    qlevels=CFG['sensitivity']['quantile_levels']
    rows=[];v=np.arange(1,qlevels+1)/(qlevels+1)
    for path in sorted((D/'micro').glob('*_1_7')):
        frame=read(path/'test.csv');spec=np.load(path/'forecast.npz')
        scores=[]
        for label in ('Z_TS','ZM_TS'):
            p,mu,phi=[spec[label+'_'+nm][:,None] for nm in ('p','mu','phi')]
            u=np.clip((v-p)/np.maximum(1e-15,1-p),0,1)
            q=betaincinv(mu*phi,(1-mu)*phi,u)
            e=frame.y.to_numpy()[:,None]-q
            scores.append(2*np.mean((v-(e<0))*e,axis=1))
        assert np.isfinite(scores).all()
        rows.extend(zip(frame.serie,frame.fold,frame.day,frame.ZM_TS-frame.Z_TS,scores[1]-scores[0]))
    x=pd.DataFrame(rows,columns=['serie','fold','day','integral','grid'])
    yy=x.groupby('serie')[['integral','grid']].mean()
    yy['conflict']=(yy.integral*yy.grid<0)
    yy['grid_tie']=yy.grid==0
    yy.to_csv(O/'grid_diagnosis.csv')
def model_distance():
    # M true risk minus oracle. Gauss-Legendre on [0,1], convergence checked.
    output=[]
    for path in sorted((D/'simulation').glob('M_*_7')):
        true=read(path/'test.csv');pred=np.load(path/'forecast.npz')
        for deg in (256,512):
            q,w=roots_legendre(deg);q=q/2+.5;w=w/2
            u=true.true_mu.to_numpy()[:,None]
            truth=betainc(u*60,(1-u)*60,q)
            for label in ['B_GLOBAL','B_LOCAL','BM_GLOBAL','BM_LOCAL','BM_TS']:
                mu,phi=[pred[label+'_'+n][:,None] for n in ('mu','phi')]
                vals=betainc(mu*phi,(1-mu)*phi,q)
                gap=((vals-truth)**2@w).mean()
                output.append([int(true.fold.iloc[0]),label,deg,gap])
    df=pd.DataFrame(output,columns=['panel','model','degree','distance'])
    df.to_csv(O/'oracle_distance.csv',index=False)
    print('max quadrature change',df.pivot(index=['panel','model'],columns='degree',values='distance').diff(axis=1)[512].abs().max())
def simulation():
    f=read(D/'simulation/test.csv')
    assert len(f.groupby(['serie','fold','k']))==288
    out=[]
    for (name,k),g in f.groupby(['serie','k']):
        v=g.groupby('fold').mean(numeric_only=True)
        assert len(v)==32
        base='B' if name=='M' else 'Z'
        for label in ['B_GLOBAL','B_TS','B_ANCHOR','Z_GLOBAL','Z_TS','Z_ANCHOR','SMAP','linear']+[base+'_LOCAL',base+'_TIME']+[base+'M_'+x for x in ['GLOBAL','LOCAL','TIME','TS','ANCHOR']]:
            if label not in v or v[label].isna().all():continue
            assert v[label].notna().all()
            delta=v[label]-v.oracle
            out.append(dict(law=name,k=k,model=label,crps=v[label].mean(),oracle=v.oracle.mean(),
                       excess=100*(v[label].mean()/v.oracle.mean()-1),se=delta.std()/np.sqrt(len(v))))
    pd.DataFrame(out).to_csv(O/'simulation.csv',index=False)
    model_distance()
def energy():
    frame=read(D/'energy_v2/test.csv')
    other=read(D/'ribeiro/monthly.csv')
    monthly=frame[frame.h==1].copy()
    assert monthly.date.str[:7].tolist()==other.month.tolist()
    assert np.allclose(monthly.y,other.y,atol=1e-14,rtol=0)
    labels=['B_GLOBAL','B_TIME','B_LOCAL','B_TS','B_ANCHOR','BM_GLOBAL','BM_TIME','BM_LOCAL','BM_TS','BM_ANCHOR',
            'linear','classical','persistence']
    panel=frame.groupby('h')[labels].mean()
    panel['n']=frame.groupby('h').size()
    panel.to_csv(O/'energy.csv')
    rec=read(D/'energy_v2/monthly_1/recursive.csv')
    assert np.allclose(rec.A,monthly.BM_LOCAL,atol=1e-14)
    assert (rec.error<=rec.bound+1e-9).all()
    print(panel[['B_GLOBAL','B_TIME','B_TS','BM_GLOBAL','BM_TS','classical','n']].to_string())
if __name__=='__main__':
    import sys
    if 'micro' in sys.argv or len(sys.argv)==1:micro('--partial' not in sys.argv);grid()
    if 'simulation' in sys.argv or len(sys.argv)==1:simulation()
    if 'energy' in sys.argv or len(sys.argv)==1:energy()

