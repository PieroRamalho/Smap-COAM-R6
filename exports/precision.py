"""Uncertainty of the comparisons and controls added after the review of 30 December 2026.

Every value comes from archived forecasts. No model is estimated here. Writes the
macros of precision.tex, one table of the article and four of the supplement (plus the list of series). See
protocol/REVIEW-2026-12-30.md for the definition of each quantity.
"""
from pathlib import Path
import json
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
import numpy as np
import pandas as pd
from scipy.special import betaincinv

from limites import code,interval,read,resampling,root,summary

KEY=['serie','fold','h','rep','day']
out=root/'diagnosticos'
macro={}


def signed(x):
    return f'${x:+.2f}$' if round(x,2) else '$0.00$'


def percent(x):
    return f'${x+0 if round(x,2) else 0:.2f}\\%$'


def table(path,lines):
    (root/path).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')


def simulation():
    """Mean paired difference over the 32 panels, with its Monte Carlo standard error."""
    pairs=[('T','G'),('L','G'),('J','G'),('Gr','G'),('Lr','Gr'),('Jr','Tr')]
    rows=[];lines=[]
    for name in ('simulation','simulation_bounded'):
        t=read(code/name/'test.csv').query('k==7')
        if lines:lines.append(r'\midrule')
        for law in ('G','T','S','TS','M'):
            g=t[t.serie==law]
            if g.empty:continue
            f='B' if law=='M' else 'Z'
            names={m+r:f'{f}{"M" if r else ""}_{v}' for r in ('','r') for m,v in
                   (('G','GLOBAL'),('T','TIME'),('L','LOCAL'),('J','TS'))}
            p=g.groupby('fold')[list(names.values())].mean()
            assert len(p)==32 and (g.groupby('fold').size()==54).all()
            cells=[]
            for a,b in pairs:
                d=1e4*(p[names[a]]-p[names[b]])
                rows.append(dict(design=name,law=law,first=a,second=b,mean=d.mean(),se=d.sem(),wins=int((d<0).sum())))
                cells.append(f'{signed(d.mean())} ({d.sem():.2f})')
            lines.append(' & '.join([law,*cells])+r' \\')
    df=pd.DataFrame(rows).set_index(['design','law','first','second'])
    df.to_csv(out/'simulation_pairs.csv')
    print(df.round(3).to_string())
    table('suplemento/laws_pairs.tex',lines)
    for law,a,b,name in (('S','L','G','simStateS'),('TS','L','G','simStateTS'),('T','T','G','simTimeT'),
                         ('T','Gr','G','simErrorT')):
        v=df.loc[('simulation',law,a,b)]
        macro[name]=f'{v["mean"]:.2f}';macro[name+'Error']=f'{v.se:.2f}'


def blocks(a,b,length,draws,seed):
    """Percentile interval of the relative change under a circular block resampling of the origins."""
    a,b=np.asarray(a),np.asarray(b);n=len(a)
    rng=np.random.default_rng(seed)
    starts=rng.integers(0,n,(draws,int(np.ceil(n/length))))
    index=((starts[:,:,None]+np.arange(length))%n).reshape(draws,-1)[:,:n]
    change=100*(a[index].mean(1)/b[index].mean(1)-1)
    return (100*(a.mean()/b.mean()-1),*np.quantile(change,[.025,.975]))


def floor():
    """Effect of the lower limit of the beta likelihood in the simulation."""
    z=read(code/'floor_scores.csv')
    oracle=read(code/'simulation/test.csv').query('k==7').groupby('serie').oracle.mean()
    limit=z.limit.max();assert len(z)==5120//2 and (z.testopt==1).all()
    n=z[(z.limit==limit)&(z.procedure=='G')].groupby('law')[['below','positive']].sum()
    share=100*n.below/n.positive
    macro['floorLow'],macro['floorHigh'],macro['floorErrorLaw']=(f'{v:.0f}' for v in (share.drop('M').min(),share.drop('M').max(),share['M']))
    excess=(100*(z.groupby(['limit','law','procedure']).crps.mean().unstack('law')/oracle-1)).stack()
    rows=[]
    for law in ('G','S'):
        for tag,cut in (('With',limit),('Without',z.limit.min())):macro[f'floor{tag}{law}']=f"{excess[cut,'G',law]:.2f}"
    for law,a,b,name in (('M','Gr','G','floorErrorGain'),('M','L','Gr','floorStateLoss'),('T','T','G','floorTimeGain')):
        for cut in (limit,z.limit.min()):
            p=z[(z.limit==cut)&(z.law==law)].pivot(index='panel',columns='procedure',values='crps');assert len(p)==32
            d=1e4*(p[a]-p[b]);rows.append(dict(law=law,first=a,second=b,limit=cut,mean=d.mean(),se=d.sem()))
        macro[name]=f'{d.mean():.2f}';macro[name+'Error']=f'{d.sem():.2f}'
    excess.rename('excess').to_csv(out/'floor_excess.csv');pd.DataFrame(rows).to_csv(out/'floor_pairs.csv',index=False)
    print(excess.unstack('law').round(2).to_string());print(pd.DataFrame(rows).round(3).to_string())


def coverage():
    """Coverage of the interval between the 5% and 95% quantiles, and the probability it contains."""
    policy=read(code/'tables/unpenalised.csv').groupby(['serie','fold','h']).model.first();rows=[]
    for (s,f,h),chosen in policy.items():
        d=code/f'micro/{s}_{f}_{h}_7';y=read(d/'test.csv').y;z=np.load(d/'forecast.npz')
        for model,name in ((chosen,'Free'),('Z_TS','Local'),('ZM_TS','Residual')):
            p,mu,phi=[z[model+'_'+k] for k in ('p','mu','phi')]
            q=betaincinv(mu*phi,(1-mu)*phi,np.clip((np.array([.05,.95])[:,None]-p)/np.maximum(1e-15,1-p),0,1))
            mass=np.where(p>=.95,p,np.where(p>=.05,.95,.9))
            rows.append(pd.DataFrame(dict(serie=s,h=h,model=name,cover=(y>=q[0])&(y<=q[1])&(y<1),mass=mass)))
    g=pd.concat(rows).groupby(['model','h','serie'])[['cover','mass']].mean()*100;g['gap']=g.cover-g['mass']
    g.to_csv(out/'coverage.csv');m=g.groupby(['model','h']).median();print(m.round(2).to_string())
    assert (m.gap<0).all()
    for model in ('Free','Local','Residual'):
        for h,tag in ((1,'One'),(3,'Three')):
            macro['mass'+model+tag]=f"{m.loc[(model,h),'mass']:.1f}";macro['gap'+model+tag]=f"{-m.loc[(model,h),'gap']:.1f}"


def energy():
    """One-year blocks: twelve monthly origins or 52 weekly origins."""
    s=json.loads((code/'experiment-settings.json').read_text(encoding='utf8'))['microbiome']['sensitivity']
    args=dict(draws=s['bootstrap_draws'],seed=s['bootstrap_seed'])
    pairs=[('B_TIME','B_GLOBAL','$T$ vs $G$'),('B_LOCAL','B_GLOBAL','$L$ vs $G$'),('B_TS','B_GLOBAL','$J$ vs $G$'),
           ('BM_GLOBAL','B_GLOBAL','$G_r$ vs $G$'),('BM_LOCAL','BM_GLOBAL','$L_r$ vs $G_r$'),
           ('BM_TS','BM_TIME','$J_r$ vs $T_r$'),('B_LOCAL','classical','$L$ vs classical')]
    data={h:read(code/'energy_v2'/('monthly_1' if h==1 else f'daily_{h}')/'test.csv') for h in (1,7,30,60)}
    rows=[];lines=[]
    for x,y,label in pairs:
        cells=[label]
        for h,d in data.items():
            assert pd.to_datetime(d.date).is_monotonic_increasing
            v=blocks(d[x],d[y],12 if h==1 else 52,**args)
            rows.append(dict(h=h,first=x,second=y,change=v[0],lo=v[1],hi=v[2]))
            # Two procedures that selected the same configuration have no interval.
            cells+=[signed(v[0]),'--' if d[x].equals(d[y]) else interval(*v[1:])]
        lines.append(' & '.join(cells)+r' \\')
    table('suplemento/energy_ranges.tex',lines)
    month=data[1];ma=read(code/'ribeiro/monthly.csv');ar=read(code/'ribeiro/ar.csv');lines=[]
    for f in (ma,ar):
        assert len(f)==len(month)==93 and np.allclose(f.y,month.y,rtol=0,atol=1e-14)
    for label,k in ((r'$\beta$','BARMA'),('Kumaraswamy','KARMA'),('Unit Burr XII','UBXII')):
        v=blocks(ma[k],ar[k],12,**args)
        rows.append(dict(h=1,first=k+' (2,1)',second=k+' (2,0)',change=v[0],lo=v[1],hi=v[2]))
        lines.append(' & '.join([label,f'{100*ar[k].mean():.3f}',f'{100*ma[k].mean():.3f}',percent(v[0]),interval(*v[1:])])+r' \\')
    table('artigo/seasonal.tex',lines)
    best=month[['B_LOCAL','B_TS','BM_LOCAL','BM_TS','classical']].mean().min()
    assert best==month.B_LOCAL.mean()
    v=blocks(ma.BARMA,month.B_LOCAL,12,**args)
    rows.append(dict(h=1,first='BARMA (2,1)',second='B_LOCAL',change=v[0],lo=v[1],hi=v[2]))
    macro['seasonRange']=interval(*v[1:])
    v=blocks(ma.BARMA,month.classical,12,**args)
    rows.append(dict(h=1,first='BARMA (2,1)',second='classical',change=v[0],lo=v[1],hi=v[2]))
    macro['seasonClassic']=percent(v[0]);macro['seasonClassicRange']=interval(*v[1:])
    df=pd.DataFrame(rows);df.to_csv(out/'energy_ranges.csv',index=False)
    print(df.round(2).to_string())
    r=df.set_index(['h','first','second'])
    for h,tag in ((7,'Week'),(30,'Month'),(60,'TwoMonths')):
        v=r.loc[(h,'B_LOCAL','B_GLOBAL')];macro['dailyState'+tag+'Range']=interval(v.lo,v.hi)
    v=r.loc[(1,'B_LOCAL','B_GLOBAL')];macro['monthStateRange']=interval(v.lo,v.hi)
    for h,tag in ((7,'Week'),(30,'Month')):
        macro['dailyMemory'+tag]=percent(r.loc[(h,'BM_TS','BM_TIME'),'change'])
    fixed=read(code/'energy_v2/monthly_1/recursive_fixed.csv')
    macro.update(fixedErrors=f'{100*fixed.frozen.mean():.3f}',recursiveErrors=f'{100*fixed.D.mean():.3f}')


def measured(weights):
    """The main comparison without imputation, at the origins that both designs evaluate."""
    names={'J':'Z_TS','T':'Z_TIME','G':'Z_GLOBAL','Jr':'ZM_TS','Tr':'ZM_TIME','Gr':'ZM_GLOBAL'}
    cols=list(names.values())
    a=read(code/'micro/test.csv').query('k==7')[KEY+['y',*cols]]
    b=read(code/'none_scores.csv').query('k==7')[KEY+['y',*cols]]
    z=a.merge(b,on=KEY,suffixes=('_i','_m'),validate='1:1')
    np.testing.assert_allclose(z.y_i,z.y_m,rtol=0,atol=1e-15)
    pairs=[('T','G'),('J','T'),('Gr','G'),('Jr','J'),('Jr','Tr')]
    show=lambda m:'$'+(m[0]+'_r' if m.endswith('r') else m)+'$'
    rows=[];value={}
    for h in (1,3,7):
        d=z[z.h==h]
        assert d.serie.nunique()==45
        for x,y in pairs:
            for tag in 'im':
                v=summary(d,f'{names[x]}_{tag}',f'{names[y]}_{tag}',weights);value[h,x,y,tag]=v
                rows.append(dict(h=h,first=x,second=y,delays=dict(i='imputed',m='measured')[tag],n=len(d),**v))
        for x in ('J','Jr'):
            v=summary(d,names[x]+'_i',names[x]+'_m',weights);value[h,x,x,'im']=v
            rows.append(dict(h=h,first=x,second=x,delays='imputed vs measured',n=len(d),**v))
    df=pd.DataFrame(rows);df.to_csv(out/'measured.csv',index=False);print(df.round(3).to_string())
    lines=[]
    for x,y in pairs:
        if lines:lines.append(r'\midrule')
        for tag,label in (('i','Imputed'),('m','Measured')):
            cells=[f'{show(x)} vs {show(y)}' if tag=='i' else '',label]
            for h in (1,3,7):
                v=value[h,x,y,tag];cells+=[signed(v['median']),interval(v['lo'],v['hi'])]
            lines.append(' & '.join(cells)+r' \\')
    table('suplemento/measured.tex',lines)
    for h,tag in ((1,'One'),(3,'Three'),(7,'Seven')):
        macro['measuredOrigins'+tag]=f"{int((z.h==h).sum()):,}"
        for x,y,name in (('Jr','Tr','State'),('Gr','G','Error')):
            v=value[h,x,y,'m'];macro['measured'+name+tag]=percent(v['median'])
            macro['measured'+name+tag+'Range']=interval(v['lo'],v['hi'])
        v=value[h,'Jr','Jr','im'];macro['imputedGain'+tag]=percent(v['median']);macro['imputedGain'+tag+'Range']=interval(v['lo'],v['hi'])
    c=read(code/'none_choices.csv').query('k==7 and model=="ZM_TS"')
    macro.update(measuredFolds=f'{len(c):,}',measuredMedian=f'{c.E.median():.0f}',measuredMax=str(int(c.E.max())))


def codings(weights):
    """Sources of the gains in Tables 5 and 6 under other representations of zeros."""
    key=['serie','fold','rep','day']
    z=read(code/'micro/test.csv').query('h==1 and k==7')[key+['Z_TS','Z_TIME','ZM_TS','ZM_TIME']]
    z=z.merge(read(code/'comparadores/results/scores.csv').query('h==1 and k==7')[key+['ZIBAR','SMAP']],on=key,validate='1:1')
    for file,tag in (('eps','alt'),('presence','ind'),('clip','same')):
        t=read(root/'ponte'/(file+'_pred.csv'))[key+['J','T','G']]
        z=z.merge(t.rename(columns={m:m+tag for m in 'JTG'}),on=key,validate='1:1')
    for file,tag in (('ma','alt'),('presence_ma','ind')):
        t=read(root/'ponte'/(file+'_pred.csv'))[key+['J','T']]
        z=z.merge(t.rename(columns={m:m+'r'+tag for m in 'JT'}),on=key,validate='1:1')
    assert len(z)==14358
    rows=[]
    for x,y,name in (('Galt','ZIBAR','zibCoding'),('Z_TS','SMAP','smapMain'),('Jalt','SMAP','smapAlt'),('Jind','SMAP','smapInd'),
                     ('Tind','SMAP','smapTimeInd'),('Jsame','Tsame','sameLimit')):
        v=summary(z,x,y,weights);rows.append(dict(first=x,second=y,**v))
        macro[name]=percent(v['median']);macro[name+'Range']=interval(v['lo'],v['hi'])
    pd.DataFrame(rows).to_csv(out/'codings.csv',index=False);print(pd.DataFrame(rows).round(4).to_string())
    for m,x in (('J','ZM_TS'),('T','ZM_TIME')):
        for tag,column in (('Main',x),('Alt',m+'ralt'),('Ind',m+'rind')):macro[f'errorLoss{tag}{m}']=f'{z[column].mean():.5f}'


def support():
    """Forecasts whose positive component kept the global estimate."""
    c=read(code/'tables/selection.csv').set_index(['model','h'])
    n=read(code/'micro/test.csv').query('k==7').groupby('h').size()
    for model,name in (('Z_TS','Plain'),('ZM_TS','Error')):
        macro['kept'+name]=f"{int(c.loc[(model,1),'short']):,}"
        for h,tag in ((1,'One'),(3,'Three'),(7,'Seven')):
            macro['kept'+name+tag]=f"{100*c.loc[(model,h),'short']/n[h]:.0f}"
    # The article gives one percentage for the two procedures.
    assert all(macro['keptPlain'+t]==macro['keptError'+t] for t in ('One','Seven'))


def example():
    """Scores of the forecast in Figure 1."""
    x=read(code/'tables/example.csv').iloc[0]
    v=read(code/'micro/test.csv').query('serie==@x.serie and fold==0 and h==1 and k==7 and day==@x.day')
    assert len(v)==1
    for m,name in (('Z_GLOBAL','G'),('Z_TS','J'),('ZM_TS','Jr')):macro['exLoss'+name]=f'{v[m].iloc[0]:.3f}'


def series():
    """The 45 series of the application, by treatment and by retrospective set."""
    info=read(code/'series_info.csv')
    assert len(info)==45 and info.serie.is_unique
    lines=[]
    for t,g in info.groupby('tratamento'):
        ids=[', '.join(sorted(s.rsplit('_',1)[1] for s in g[g.conjunto==c].serie)) for c in 'ABC']
        lines.append(' & '.join([t,*ids])+r' \\')
    table('suplemento/series.tex',lines)


def main():
    weights=resampling()
    simulation();floor();coverage();energy();measured(weights);codings(weights);support();example();series()
    text=''.join('\\newcommand{\\'+k+'}{'+v+'}\n' for k,v in macro.items())
    for part in ('artigo','suplemento'):(root/part/'precision.tex').write_text(text,encoding='utf8',newline='\n')
    print(text)


if __name__=='__main__':main()
