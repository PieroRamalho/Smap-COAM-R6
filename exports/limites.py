"""Sensitivity of the state weights to the representation of zeros, and the bounded simulation.

Writes the macros used by the article and two supplementary tables. See
protocol/CONTROLS-2026-12-22.md for the definition of each fit.
"""
from pathlib import Path
import json
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
code=root.parent/'entrega'/'codigo'
key=['serie','fold','rep','day']
CONTRASTS=[('J','T','JT'),('Jr','Tr','JrTr')]


def read(p):
    return pd.read_csv(p,float_precision='round_trip')


def fits():
    """Losses at the origins of the article, one frame per representation."""
    micro=read(code/'micro/test.csv').query('h==1 and k==7').set_index(key).sort_index()
    assert len(micro) and micro.index.is_unique
    val=read(code/'micro/choices.csv').query('h==1 and k==7').pivot(index=['serie','fold'],columns='model',values='val')
    names={'J':'Z_TS','T':'Z_TIME','G':'Z_GLOBAL'}
    out={'main':pd.DataFrame({m+r:micro[v.replace('Z_',f+'_')] for r,f in (('','Z'),('r','ZM')) for m,v in names.items()})}
    scores={}
    for arm,plain,errors in [('alt','eps','ma'),('ind','presence','presence_ma'),('indalt','presence_eps','presence_eps_ma')]:
        df=pd.DataFrame(index=micro.index)
        for suffix,file in (('',plain),('r',errors)):
            t=read(root/'ponte'/(file+'_pred.csv')).set_index(key).sort_index()
            assert t.index.equals(micro.index)
            np.testing.assert_allclose(t.y,micro.y,rtol=0,atol=1e-15)
            c=read(root/'ponte'/(file+'_choices.csv')).pivot(index=['serie','fold'],columns='model',values='val')
            for m in names:df[m+suffix]=t[m];scores[arm,m+suffix]=c[m]
        out[arm]=df
    # Validation keeps, for each procedure and fold, the original coordinates unless the indicators score lower.
    folds=micro.index.droplevel(['rep','day'])
    chosen=pd.DataFrame(index=micro.index);share={}
    for r,f in (('','Z'),('r','ZM')):
        for m,v in names.items():
            better=scores['ind',m+r]<val[v.replace('Z_',f+'_')].reindex(scores['ind',m+r].index)
            chosen[m+r]=np.where(better.reindex(folds).to_numpy(),out['ind'][m+r],out['main'][m+r])
            share[m+r]=int(better.sum())
    out['val']=chosen
    return out,share,len(val)


def longer(lead):
    """The same representations at three or seven days, at the origins of the article."""
    micro=read(code/'micro/test.csv').query('h==@lead and k==7').set_index(key).sort_index()
    out={'main':pd.DataFrame({'J':micro.Z_TS,'T':micro.Z_TIME,'Jr':micro.ZM_TS,'Tr':micro.ZM_TIME})}
    for arm,plain,errors in [('alt','eps','ma'),('ind','presence','presence_ma')]:
        df=pd.DataFrame(index=micro.index)
        for suffix,file in (('',plain),('r',errors)):
            t=read(root/'ponte'/f'h{lead}_{file}_pred.csv').set_index(key).sort_index()
            assert t.index.equals(micro.index)
            np.testing.assert_allclose(t.y,micro.y,rtol=0,atol=1e-15)
            c=read(root/'ponte'/f'h{lead}_{file}_choices.csv')
            assert (c.testopt==1).all() and (c.validopt==1).all()
            for m in ('J','T'):df[m+suffix]=t[m]
        out[arm]=df
    return out


def resampling():
    """The same multiplicities of the test replicates as in diagnosticos.py."""
    s=json.loads((code/'experiment-settings.json').read_text(encoding='utf8'))['microbiome']['sensitivity']
    counts=np.random.default_rng(s['bootstrap_seed']).multinomial(8,[1/8]*8,size=(6,s['bootstrap_draws']))
    return np.vstack([np.ones((1,48),int),counts.transpose(1,0,2).reshape(s['bootstrap_draws'],-1)])


def summary(df,x,y,weights):
    z=df.reset_index();z['treat']=z.serie.str[:2]
    block=pd.MultiIndex.from_product([sorted(z.treat.unique()),range(1,9)],names=['treat','rep'])
    def total(v):
        return weights@z.groupby(['serie','treat','rep'])[v].sum().unstack(['treat','rep']).reindex(columns=block).fillna(0).to_numpy().T
    change=100*(total(x)/total(y)-1)
    assert np.isfinite(change).all() and change.shape[1]==45
    med=np.median(change,axis=1)
    lo,hi=np.quantile(med[1:],[.025,.975])
    return dict(median=med[0],lo=lo,hi=hi,wins=int((change[0]<0).sum()),loss1=df[x].mean(),loss2=df[y].mean())


def bounded():
    """Percentage excess over the oracle, and the share of zeros over every generated day."""
    out=[]
    for name in ('simulation','simulation_bounded'):
        t=read(code/name/'test.csv').query('k==7 and serie!="M"')
        for law,g in t.groupby('serie'):
            panel=g.groupby('fold').mean(numeric_only=True)
            assert len(panel)==32
            row=dict(design=name,law=law,zeros=zeros(law,name),oracle=panel.oracle.mean())
            for m in ('GLOBAL','TIME','LOCAL','TS'):
                for f in ('Z','ZM'):row[f+'_'+m]=100*(panel[f+'_'+m].mean()/panel.oracle.mean()-1)
            for label,x,y in (('time','Z_TIME','Z_GLOBAL'),('state','Z_LOCAL','Z_GLOBAL'),('joint','Z_TS','Z_GLOBAL')):
                d=1e4*(panel[x]-panel[y])
                row.update({label:d.mean(),label+'_se':d.sem()})
            out.append(row)
    return pd.DataFrame(out).set_index(['design','law'])


def zeros(law,name):
    import sys
    os.environ['SMAP_EXPERIMENT']='simulation'
    sys.path.insert(0,str(code))
    import design,simulation
    settings=json.loads((code/'experiment-settings.json').read_text(encoding='utf8'))['simulation']
    design.EPS=settings['logit_epsilon'] if name=='simulation' else settings['bounded']['logit_epsilon']
    return float(np.mean([(simulation.generate(law,i)[0]==0).mean() for i in range(settings['panels'])]))


def imputation():
    """Hidden observed days, and the main comparison with the last observed value as imputation."""
    d=read(root/'ponte/hidden.csv')
    assert len(d)==45
    macro=dict(hiddenBeatMean=str(int((d.median_mae<d.mean_mae).sum())),hiddenBeatLast=str(int((d.median_mae<d.last_mae).sum())),
               hiddenExcess=f'{(100*(d.median_mae/d.last_mae-1)).median():.1f}')
    names=dict(median='Median of the beta ARMA model',mean='Mean of the beta ARMA model',last='Last observed value')
    lines=[f"{label}&{d[k+'_mae'].mean():.4f}&{d[k+'_zero'].mean():.3f}"+r'\\' for k,label in names.items()]
    (root/'suplemento/hidden.tex').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    z=read(code/'last_scores.csv')
    for h,name in ((1,'One'),(3,'Three'),(7,'Seven')):
        m=z[(z.k==7)&(z.h==h)].groupby('serie')[['ZM_TS','ZM_TIME']].mean()
        assert len(m)==45
        macro['last'+name]=f'${(100*(m.ZM_TS/m.ZM_TIME-1)).median():.2f}\\%$'
    return macro


def interval(lo,hi):
    """One decimal, or two when one decimal would hide the sign of a limit."""
    return '$['+','.join(f'{v:.2f}' if round(v,1)==0 else f'{v:.1f}' for v in (lo,hi))+']$'


def ones():
    """Observed values equal to one, which the ZIB model does not represent."""
    import sys
    sys.path.insert(0,str(code))
    import design
    count={k:int((y[np.isfinite(y)]==1).sum()) for k,y in design.data().items()}
    return dict(onesCount=str(sum(count.values())),onesSeries=str(sum(v>0 for v in count.values())),
                observedTotal=f'{sum(int(np.isfinite(y).sum()) for y in design.data().values()):,}')


def main():
    frames,share,nfold=fits();weights=resampling();rows=[]
    for arm,df in frames.items():
        for x,y,lab in CONTRASTS:rows.append(dict(setting=arm,contrast=lab,n=len(df),**summary(df,x,y,weights)))
    r=pd.DataFrame(rows).set_index(['setting','contrast'])
    r.to_csv(root/'diagnosticos/limites.csv')
    print(r.round(6).to_string());print('folds with indicators chosen by validation',share,'of',nfold)
    macro={'altStateGain':f"{-r.loc[('alt','JrTr'),'median']:.2f}"}
    for arm,tag in (('alt','Alt'),('ind','Ind'),('val','Val')):
        for _,_,c in CONTRASTS:
            v=r.loc[arm,c];name='zero'+tag+c
            macro[name]=f"${v['median']:.2f}\\%$";macro[name+'Range']=interval(v.lo,v.hi);macro[name+'Wins']=str(int(v.wins))
    for m in ('J','T'):
        for arm,tag in (('main','Main'),('alt','Alt'),('ind','Ind')):macro['zeroLoss'+tag+m]=f'{frames[arm][m].mean():.6f}'
    s=bounded();s.to_csv(root/'diagnosticos/bounded.csv');print(s.round(4).to_string())
    low,high=s.loc['simulation'].zeros.min(),s.loc['simulation'].zeros.max()
    macro.update(shareLow=f'{100*low:.0f}',shareHigh=f'{100*high:.0f}')
    low,high=s.loc['simulation_bounded'].zeros.min(),s.loc['simulation_bounded'].zeros.max()
    law=s.loc['simulation_bounded','S']
    macro.update(shareBoundLow=f'{100*low:.0f}',shareBoundHigh=f'{100*high:.0f}',
                 boundState=f'{law.state:.2f}',boundStateError=f'{law.state_se:.2f}')
    macro.update(imputation())
    macro.update(ones())
    for h,tag in ((3,'Three'),(7,'Seven')):
        frames_h=longer(h)
        for x,y,c in CONTRASTS:
            v=summary(frames_h['ind'],x,y,weights);name='zeroInd'+c+tag
            macro[name]=f"${v['median']:.2f}\\%$";macro[name+'Range']=interval(v['lo'],v['hi']);macro[name+'Wins']=str(v['wins'])
    text=''.join('\\newcommand{\\'+k+'}{'+v+'}\n' for k,v in macro.items())
    for part in ('artigo','suplemento'):(root/part/'bound.tex').write_text(text,encoding='utf8',newline='\n')
    label=dict(main='Coordinates only',alt=r'Coordinates only, $\epsilon=10^{-3}$',ind='With indicators',
               indalt=r'With indicators, $\epsilon=10^{-3}$',val='Coding chosen by validation')
    lines=[]
    for x,y,c in CONTRASTS:
        if lines:lines+=[r'\midrule',r'Representation of zeros&$J_r$&$T_r$&$\Delta$&Range&W\\\midrule']
        for arm in ('main','alt','ind','indalt','val'):
            v=r.loc[arm,c]
            lines.append(' & '.join([label[arm],f"{v.loss1:.5f}",f"{v.loss2:.5f}",f"${v['median']:+.2f}$",interval(v.lo,v.hi),str(int(v.wins))])+r' \\')
    (root/'suplemento/presence.tex').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    ahead={(h,arm,c):summary(df,x,y,weights) for h in (3,7) for arm,df in longer(h).items() for x,y,c in CONTRASTS}
    pd.DataFrame(ahead).T.rename_axis(['h','setting','contrast']).to_csv(root/'diagnosticos/limites_longer.csv')
    print(pd.DataFrame(ahead).T.round(4).to_string())
    lines=[]
    for x,y,c in CONTRASTS:
        if lines:lines.append(r'\midrule')
        for arm in ('main','alt','ind'):
            cells=['$'+x.replace('Jr','J_r')+'$ vs $'+y.replace('Tr','T_r')+'$' if arm=='main' else '',label[arm]]
            for h in (3,7):
                v=ahead[h,arm,c];cells+=[f"${v['median']:+.2f}$",interval(v['lo'],v['hi']),str(v['wins'])]
            lines.append(' & '.join(cells)+r' \\')
    (root/'suplemento/presence_h.tex').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    lines=[]
    for law in ('G','T','S','TS'):
        v=s.loc['simulation_bounded',law]
        lines.append(' & '.join([law,f'{100*v.zeros:.0f}',f'{v.oracle:.5f}']+[f'{v[f+"_"+m]:.2f}' for f in ('Z','ZM') for m in ('GLOBAL','TIME','LOCAL','TS')])+r' \\')
    (root/'suplemento/bounded.tex').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')


if __name__=='__main__':main()
