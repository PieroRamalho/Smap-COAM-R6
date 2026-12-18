"""Validate stored fits against calendars, observations, 2018 archive and scores."""
from pathlib import Path
import os
for var in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
import pandas as pd
import numpy as np
from scipy.special import betaincc, betaln
D=Path(__file__).resolve().parent
SRC=D.parents[1]/'entrega'/'codigo'
def read(p):
    return pd.read_csv(p,float_precision='round_trip')
def audit():
    data=read(SRC/'ear.csv')
    y=pd.Series(data.ear.to_numpy()/100,index=pd.to_datetime(data.data))
    calendar=read(D/'calendar.csv')
    assert len(calendar)==15
    keys=['E','tau','theta','H','lam']
    labs={'GLOBAL':'G','TIME':'T','LOCAL':'L','TS':'J'}
    rows=[]
    tol=0.
    flags=[]
    for row in calendar.itertuples():
        h=row.h
        folder=D/'runs'/f"{row.window.replace('-','_')}_{h}"
        old=SRC/'energy_v2'/f'daily_{h}'
        test=read(folder/'test.csv')
        prev=read(old/'test.csv')
        for c in ['date','issue','y','day']:
            assert np.array_equal(test[c],prev[c])
        dates=pd.to_datetime(test.date)
        issue=pd.to_datetime(test.issue)
        assert np.all(issue.dt.weekday==0) and np.all((dates-issue).dt.days==h)
        assert np.array_equal(test.y,y.loc[dates].to_numpy())
        assert pd.to_datetime(row.train_through)<=pd.to_datetime(row.val_start)
        assert pd.to_datetime(row.val_through)<=pd.to_datetime(row.test_start)
        assert pd.to_datetime(row.refit_through)<=pd.to_datetime(row.test_start)
        val=read(folder/'validation.csv')
        choices=read(folder/'choices.csv')
        if row.window=='2018-2018':
            pd.testing.assert_frame_equal(test,prev[test.columns],check_exact=True)
            pd.testing.assert_frame_equal(choices,read(old/'choices.csv'),check_exact=True)
            pd.testing.assert_frame_equal(val,read(old/'validation.csv'),check_exact=True)
        forecasts=np.load(folder/'forecast.npz')
        if not val.opt_ok.all() or not choices.validopt.all() or not choices.testopt.all():
            flags.append((row.window,h,int((~val.opt_ok).sum()),int((choices.validopt==0).sum()),int((choices.testopt==0).sum())))
        for r in choices.itertuples():
            family,mode=r.model.split('_')
            if mode=='ANCHOR':continue
            sub=val[(val.family==family)&(val.lam==0)]
            if mode in ('TIME','GLOBAL'):sub=sub[sub.theta==0]
            if mode in ('LOCAL','GLOBAL'):sub=sub[sub.H==0]
            best=sub.sort_values(['CRPS']+keys).iloc[0]
            assert r.val==best.CRPS and all(getattr(r,k)==best[k] for k in keys)
            mu,phi=(forecasts[r.model+'_'+k] for k in ('mu','phi'))
            a=mu*phi;b=phi-a
            obs=test.y.to_numpy()
            alt=obs*(1-2*betaincc(a,b,obs))+mu*(2*betaincc(a+1,b,obs)-1)-2*np.exp(betaln(a+a,b+b)-2*betaln(a,b))/phi
            tol=max(tol,np.abs(test[r.model]-alt).max())
            base=test[family+'_GLOBAL'].mean()
            rows.append(dict(window=row.window,h=h,family=family,model=labs[mode],n=len(test),nval=row.n_tune,
                             E=r.E,tau=r.tau,H=r.H,theta=r.theta,CRPS=test[r.model].mean(),base=base,
                             delta=100*(test[r.model].mean()/base-1),validopt=r.validopt,testopt=r.testopt,short=r.short))
    assert tol<1e-10
    print('2018 validation losses, selected parameters, per-origin losses identical to original, h=7,30,60.')
    print('Maximum discrepancy against beta survival-function formula',tol,'Optimisation flags',flags)
    df=pd.DataFrame(rows).sort_values(['window','h','family','model'])
    assert len(df)==120
    df.rename(columns={'H':'half_life_code'}).to_csv(D/'contrasts.csv',index=False)
    df['label']=df.model+df.family.map({'B':'','BM':'r'})
    tab=df.pivot(index=['window','h'],columns='label',values='delta')[['T','L','J','Tr','Lr','Jr']]
    print(tab.round(4).to_string())
    print(df[df.model=='T'].pivot(index=['window','h'],columns='family',values='H'))
    print(df[df.model=='J'].pivot(index=['window','h'],columns='family',values='H'))
    return tab,df

def generate(tab,df):
    def number(z):
        return '0.00' if z==0 else f'{z:+.2f}'
    def run(year,mode):
        return df[(df.window==year)&(df.h==60)&(df.family=='B')&(df.model==mode)].iloc[0]
    def valdelta(year):
        v=read(D/'runs'/f"{year.replace('-','_')}_60"/'validation.csv')
        c=v[(v.family=='B')&(v.E==12)&(v.tau==30)&(v.theta==0)&(v.lam==0)].set_index('H').CRPS
        assert len(c)==2
        return 100*(c.loc[365.]/c.loc[0.]-1)
    annual=tab.loc['2018-2018',60]
    pooled=tab.loc['2015-2018',60]
    assert annual['J']==annual['T']>0 and pooled['J']==pooled['L']<0
    assert all((r.E,r.tau)==(12,30) for r in [run(w,m) for m in ('G','J') for w in ('2015-2018','2018-2018')])
    assert np.array_equal(read(D/'runs/2018_2018_60/test.csv').B_GLOBAL,read(D/'runs/2015_2018_60/test.csv').B_GLOBAL)
    assert valdelta('2018-2018')<0<valdelta('2015-2018')
    for h in (30,60):
        for k in ('J','Jr'):
            assert tab.loc[('2015-2018',h),k]==tab.loc[('2015-2018',h),k.replace('J','L')]<0
    text=r"""\paragraph{Sensitivity to the validation period.}
We repeated the daily beta model search using each year from 2015 to 2018
separately and the four years together. All searches used the same
2019 refit cutoff and test dates. At 60 days, validation in 2018
and in the four-year window selected the same delay vector
$(E,\tau)=(12,30)$ for $G$ and $J$. Holding that vector fixed
at $\theta=0$, a one-year half-life reduced validation CRPS by
@ANNUAL@\% in 2018 and raised it by @POOLED@\% in the longer window.
The resulting joint forecasts used time alone in the first case
and state alone in the second. Their changes in test CRPS relative
to the same $G$ were $+@JT@\%$ and $-@JL@\%$, respectively.
State weighting itself was sensitive to tuning. With validation
in 2017, $L$ raised test CRPS by @STATE@\% at 60 days.
Online Resource~1 gives all windows, including the residual models.
"""
    for k,v in [('ANNUAL',-valdelta('2018-2018')),('POOLED',valdelta('2015-2018')),
                ('JT',annual['J']),('JL',-pooled['J']),('STATE',tab.loc[('2017-2017',60),'L'])]:
        text=text.replace('@'+k+'@',f'{v:.2f}')
    (D/'sensitivity.tex').write_text(text,encoding='utf8')
    opt=run('2017-2017','L')
    assert opt.theta==10
    header=r"""\paragraph{Changing the validation years.}
We performed an exploratory sensitivity analysis after examining
the 2018 selection. In each window we fitted the validation library
to targets observed by 1 January of its first year. We scored Monday
issues from that date with outcomes observed by 1 January immediately
after the last year. The four-year window uses a single library
fitted at the start of 2015. This changes both the initial training
span and the validation sample. We repeated the lag screen, parameter
selection and refit at the start of 2019. Each horizon uses identical
test origins across windows. The comparisons share these observations.

\begin{table}[htbp]\centering\small
\caption{Test CRPS changes (\%) after selecting the direct beta models
in each window. $T,L,J$ are relative to $G$, and $T_r,L_r,J_r$
to $G_r$ selected in the same window. Negative entries indicate
lower mean CRPS. The reference models can change across rows.
$n_v$ counts validation origins.}\label{esm:years}
\begin{tabular}{@{}lrrrrrrrr@{}}\toprule
Window&Days&$n_v$&$T$&$L$&$J$&$T_r$&$L_r$&$J_r$\\\midrule"""
    rows=[header]
    for i,w in enumerate(['2015-2015','2016-2016','2017-2017','2018-2018','2015-2018']):
        if i: rows.append(r'\midrule')
        for h in (7,30,60):
            label=(w.replace('-','--') if i==4 else w[:4]) if h==7 else ''
            n=df[(df.window==w)&(df.h==h)].nval.unique().item()
            rows.append(' & '.join([label,str(h),str(n)]+['$'+number(x)+'$' for x in tab.loc[w,h]])+r' \\')
    rows.append(r"""\bottomrule\end{tabular}
\end{table}

For 30 and 60 days, both time-only searches selected uniform
weights using 2015, 2016 or the full window. They selected the
365-day half-life using 2017 or 2018. In the 2017 search at 60
days, $L$ reached $\theta=10$. The support safeguard returned
the global fit for the selected lag set at @SHORT@ of @N@ origins.
In the four-year search the joint procedures selected state
weighting alone at both longer horizons.
""".replace('@SHORT@',str(int(opt.short))).replace('@N@',str(int(opt.n))))
    (D/'sensitivity_full.tex').write_text('\n'.join(rows),encoding='utf8')

if __name__=='__main__':
    generate(*audit())

