"""Delete every positive penalty from the selection menu without looking at test scores."""
from evaluate import *
def main(complete=False):
    choices=read(D/'micro/choices.csv')
    choices=choices[choices.k==7]
    m=read(D/'micro/test.csv').query('k==7').copy()
    kf=KEY[:4];params=choices.pivot(index=kf,columns='model',values='val')
    unpen=params[['B_TS','Z_TS']].idxmin(axis=1)
    assert np.allclose(params[['B_ANCHOR','Z_ANCHOR']].min(axis=1),params.SELECT,rtol=0,atol=0)
    for label in ('B','Z','ZM'):
        assert (params[label+'_ANCHOR']<=params[label+'_TS']).all()
    cfg=choices.set_index(kf+['model']).sort_index()
    def chosen(keys,labels):
        x=cfg.loc[[(*k,v) for k,v in zip(keys,labels)]].reset_index()
        assert not x.duplicated(kf).any()
        return x
    fm=chosen(unpen.index,unpen.values);assert (fm.lam==0).all()
    m=m.merge(fm[kf+['model']],on=kf,validate='many_to_one')
    m['FREE']=np.where(m.model=='Z_TS',m.Z_TS,m.B_TS)
    m[KEY+['y','FREE','SELECT','model']].to_csv(O/'unpenalised.csv',index=False)
    def tail(a):
        x=np.sort(a);return x[-int(ceil(len(x)*.1)):].mean()
    out=[];perf=[]
    for a,b in [('SELECT','FREE'),('Z_ANCHOR','Z_TS'),('B_ANCHOR','B_TS'),('ZM_ANCHOR','ZM_TS')]:
        free=fm.copy() if b=='FREE' else choices[choices.model==b].copy()
        free['ratio']=free.m/(free.E+2+int(b=='ZM_TS'))
        free['low']=free.ratio<=free.groupby('h').ratio.transform('quantile',q=.25)
        free['big']=free.E>=5
        z=m.merge(free[kf+['ratio','low','big']],on=kf,validate='many_to_one')
        z=z.merge(choices[choices.model==a][kf+['lam']],on=kf,validate='many_to_one')
        for h,d in z.groupby('h'):
            for name,r in [('all',d),('low',d[d.low]),('E5',d[d.big])]:
                if not len(r):continue
                by=r.groupby('serie')
                rel=100*(by[a].mean()/by[b].mean()-1)
                folds=r.drop_duplicates(kf)
                out.append(dict(first=a,second=b,h=h,stratum=name,n=len(r),series=len(rel),folds=len(folds),
                   used=(folds.lam>0).sum(),changed=(r[a]!=r[b]).sum(),pct=rel.median(),p=signed(rel),
                   win=(rel<0).sum(),tie=(rel==0).sum(),loss=(rel>0).sum(),allpct=100*(r[a].mean()/r[b].mean()-1),
                   tail=100*(tail(r[a])/tail(r[b])-1)))
        assert (z[z.lam==0][a]==z[z.lam==0][b]).all()
    pd.DataFrame(out).to_csv(O/'removal.csv',index=False)
    if complete:
        comp=read(D/'comparadores/results/scores.csv')
        m=m.merge(comp[KEY+['y']+REFS],on=KEY+['y'],validate='one_to_one')
        assert len(m)==len(comp)
        for h,d in m.groupby('h'):
            for x in REFS+['Z_TS','ZM_TS']:
                av=d.groupby('serie')[['FREE',x]].mean()
                pct=100*(av.FREE/av[x]-1)
                perf.append(dict(h=h,method=x,n=len(av),pct=pct.median(),p=signed(pct),wins=(pct<0).sum(),ties=(pct==0).sum()))
        pd.DataFrame(perf).to_csv(O/'free_comparisons.csv',index=False)
if __name__=='__main__':
    import sys
    main('--full' in sys.argv)

