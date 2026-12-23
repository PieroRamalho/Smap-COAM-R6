"""Match measured origins, re-score current predictive distributions and trace joint vs calendar weighting."""
from ajustes import HERE,CODE,OLD,ZipFile,pd,np,SENS,CFG
from scipy.special import betaincinv
K=['serie','fold','rep','day']
DIM=K[:2]
def read(p):
    return pd.read_csv(p,float_precision='round_trip')
def clean(df):
    x=df.rename(columns={'origin':'day','target':'y','TIMESTATE_zib':'J','TIME_zib':'T','Z_TS':'J','Z_TIME':'T','Z_GLOBAL':'G'})
    assert not x.duplicated(K).any()
    assert (x.rep==x.fold+1).all()
    assert (x.day%1==0).all()
    x['day']=x.day.astype(int)
    assert np.isfinite(x[['J','T','y']]).all().all()
    return x.set_index(K)[['y','J','T']+(['G'] if 'G' in x.columns else [])].sort_index()
def new():
    frames=[]
    levels=np.arange(1,SENS['quantile_levels']+1)/(SENS['quantile_levels']+1)
    for p in sorted((CODE/'micro').glob('*_1_7')):
        df=read(p/'test.csv')
        with np.load(p/'forecast.npz') as z:
            for short,label in [('J','Z_TS'),('T','Z_TIME'),('G','Z_GLOBAL')]:
                mass,mu,phi=[z[label+'_'+v][:,None] for v in ('p','mu','phi')]
                q=betaincinv(mu*phi,(1-mu)*phi,((levels-mass)/np.maximum(1.e-15,1-mass)).clip(0.,1.))
                u=df.y.to_numpy()[:,None]-q
                df[short]=np.mean(2*np.maximum(u*levels,u*(levels-1)),axis=1)
        frames.append(df[K+['y','J','T','G']])
    return clean(pd.concat(frames,ignore_index=True))
def old():
    with ZipFile(OLD) as z:
        masked=pd.concat([read(z.open(n)) for n in sorted(z.namelist()) if '/reajuste-v1/' in n and '_X_' in n and n.endswith('.csv')])
        s=read(z.open('frentes/bibliografia/e-por-dobra-v1/origens-comuns.csv'))
        assert len(masked)==11513 and len(s)==11422
        assert (np.abs(s.target_published-s.target_nested)<1e-12).all()
        frames={}
        for label in ('published','shared','nested'):
            cols=['target_'+label,'TIMESTATE_zib_'+label,'TIME_zib_'+label]
            frames[label]=clean(s[K[:3]+['origin']+cols].rename(columns=dict(zip(cols,['y','J','T']))))
        masked=clean(masked)
        assert np.allclose(masked.loc[frames['published'].index],frames['published'],atol=1e-14,rtol=1e-14)
        return masked,frames
def run():
    prior,f=old()
    actual=clean(read(CODE/'micro/test.csv').query('k==7 and h==1'))
    grid=new()
    assert len(actual)==len(grid) and grid.index.equals(actual.index)
    arms={'older':prior,'calendar':f['shared'],'fold':f['nested'],'new_grid':grid,'new':actual}
    if (HERE/'tau_pred.csv').exists():
        tau=clean(read(HERE/'tau_pred.csv'));arms['tau']=tau
        c=read(HERE/'tau_choices.csv').query('model=="J"').set_index(DIM)
        d=read(CODE/'folds.csv').query('k==7 and h==1 and test>0').set_index(DIM)
        v=c.join(d[['E','tau','E2','tau2']],rsuffix='_0')
        top=v.apply(lambda x:'|'.join(dict.fromkeys((str(int(x.E_0)),str(int(x.E2))))) if x.tau_0==x.tau2==1 else '-',axis=1)
        test=v.loc[v.top==top]
        print('Identical screened candidate lists',len(test))
        ref=tau.join(test[[]],how='inner')
        delta=(actual.loc[ref.index]-ref).abs().max()
        print(delta)
        assert delta.max()<1.e-11
    if (HERE/'legacy_pred.csv').exists():arms['legacy']=clean(read(HERE/'legacy_pred.csv'))
    if (HERE/'time_pred.csv').exists():
        ext=read(HERE/'time_pred.csv').set_index(K).sort_index()
        assert ext.index.equals(actual.index) and np.array_equal(ext.y,actual.y)
        chosen=read(HERE/'time_choices.csv')
        unchanged=chosen[chosen.H==chosen.old_H].set_index(DIM)
        check=ext.join(unchanged[[]],how='inner')
        assert np.array_equal(check['T'],actual.loc[check.index,'T']) and chosen.success.all()
        ext['J']=actual['J']
        arms['time']=ext[['y','J','T']].copy()
        ext.loc[ext.Jtake,'J']=ext.loc[ext.Jtake,'T']
        arms['timeBoth']=ext[['y','J','T']].copy()
    if (HERE/'clip_pred.csv').exists():arms['clip']=clean(read(HERE/'clip_pred.csv'))
    if (HERE/'eps_pred.csv').exists():arms['eps']=clean(read(HERE/'eps_pred.csv'))
    if (HERE/'eps_grid.csv').exists():arms['eps_grid']=clean(read(HERE/'eps_grid.csv'))
    for name,a in arms.items():
        assert a.index.is_unique
        a.to_csv(HERE/(name+'_matched.csv')) if name in ['older','new_grid'] else None
        p=actual.join(a,how='inner',rsuffix='_other')
        assert np.max(np.abs(p.y-p.y_other))<1e-12
    rows=[];ratios=[]
    def register(setname,names,common=True,force=None):
        idx=arms[names[0]].index
        for lab in names[1:]:idx=idx.intersection(arms[lab].index)
        if force is not None:idx=idx.intersection(force)
        g={lab:arms[lab].loc[idx].groupby('serie').mean() for lab in names}
        valid={lab:g[lab].index[g[lab]['T']>0] for lab in names}
        pos=valid[names[0]]
        for lab in names[1:]:pos=pos.intersection(valid[lab])
        for lab in names:
            obs=arms[lab].loc[idx]
            series=g[lab].loc[pos if common else valid[lab]]
            a=100*(series['J']/series['T']-1)
            js=obs['J'].mean();ts=obs['T'].mean()
            rows.append(dict(set=setname,arm=lab,n=len(obs),folds=len(obs.index.droplevel(['rep','day']).unique()),den=len(series),win=(a<0).sum(),tie=(a==0).sum(),median=a.median(),q1=a.quantile(.25),q3=a.quantile(.75),J=js,T=ts,pooled=100*(js/ts-1),Jseries=g[lab]['J'].mean(),Tseries=g[lab]['T'].mean()))
            for s in series.index:
                ratios.append(dict(set=setname,arm=lab,serie=s,J=series.loc[s,'J'],T=series.loc[s,'T'],pct=a.loc[s]))
    for k in arms:register('own',[k])
    register('S4',['older','calendar','fold'])
    register('oldnew',['older','new_grid','new'])
    if 'eps_grid' in arms:register('cutoffs',['older','eps_grid','new_grid','eps','new'])
    register('oldnew_all',['older','new_grid','new'],False)
    register('current',['new_grid','new'])
    if 'tau' in arms:register('tau_vs_all',['tau','new'])
    if 'legacy' in arms:register('chain',['older','calendar','fold','new_grid','new','tau','legacy'])
    df=pd.DataFrame(rows)
    df.to_csv(HERE/'comparisons.csv',index=False);pd.DataFrame(ratios).to_csv(HERE/'series.csv',index=False)
    print(df[['set','arm','n','den','win','median','J','T','pooled']].round(6).to_string(index=False))
    assert abs(df.loc[(df['set']=='own')&(df.arm=='older'),'median'].item()+1.73)<.005
    if CFG.get('imputation','none')=='none':
        assert abs(df.loc[(df['set']=='own')&(df.arm=='new'),'median'].item()+8.72)<.005
if __name__=='__main__':run()

