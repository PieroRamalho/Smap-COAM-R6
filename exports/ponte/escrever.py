"""Write the extra ESM subsection from the paired comparisons and memory checks."""
from ponte import HERE,CODE,K,clean,read,pd,np
def update():
    reg=read(HERE/'comparisons.csv').set_index(['set','arm'])
    a=read(CODE/'micro/test.csv').query('k==7 and h==1').set_index(K).sort_index()
    g=read(HERE/'eps_pred.csv').set_index(K).sort_index()
    r=read(HERE/'ma_pred.csv').set_index(K).sort_index()
    assert a.index.equals(r.index) and r.index.equals(g.index)
    assert (r.y==a.y).all() and (g.y==a.y).all()
    for arm in ['eps','ma','clip','tau','legacy']:
        z=read(HERE/(arm+'_choices.csv'))
        print(arm,len(z)//3,len(z[(z.validopt!=1)|(z.testopt!=1)]),z.fallback.sum())
    warnings=read(HERE/'ma_choices.csv').query('validopt==0')
    print('validation warnings',len(warnings.drop_duplicates(['serie','fold'])),'test warnings',int((read(HERE/'ma_choices.csv').testopt==0).sum()))
    if len(warnings):
        retry=read(HERE/'retry_summary.csv').set_index(['run','ref'])
        assert retry.loc['initial'].equals(retry.loc['retry'])
        assert read(HERE/'retry_fits.csv').success.all()
        theta=read(HERE/'retry_choices.csv').query('model=="J"').set_index('run').theta
    memo=[]
    for lab,baseline,mem in [('main',a.Z_TS,a[['ZM_TIME','ZM_TS']].rename(columns={'ZM_TIME':'T','ZM_TS':'J'})),('old',g['J'],r)]:
        for pair,m in [('Tr',mem['T']),('J',baseline)]:
            q=mem['J'].groupby('serie').mean();v=m.groupby('serie').mean()
            assert len(q)==45 and min(v)>0
            memo.append(dict(limits=lab,ref=pair,J=mem['J'].mean(),T=m.mean(),median=(100*(q/v-1)).median(),win=(q<v).sum(),n=len(m),den=len(q)))
    mem=pd.DataFrame(memo)
    mem.to_csv(HERE/'memory.csv',index=False)
    print(mem.to_string(index=False))
    own=reg.loc['own'];matched=reg.loc['cutoffs'];tau=reg.loc['tau_vs_all']
    assert matched.n.nunique()==matched.den.nunique()==1
    def n(k):return format(int(k),',')
    def key(x):return f'{x["median"]:.2f}'
    def line(label,x):
        return label+f' & {n(x.n)} & {x.J:.5f} & {x["T"]:.5f} & $'+key(x)+f'$ & {n(x.win)}/{n(x.den)}'+r'\\'
    text=r'''\subsection{Reconciling the one-day transfer contrasts}
\label{esm:bridge}

An earlier measured-data refit used a single embedding dimension
per series, a different validation calendar and $S_{39}$ for
selection and scoring. Its median change from $T$ to $J$ was
$@old\%$ over @orig origins and @den defined series ratios.
Both procedures used ZIB without a local penalty or residual.
Delay vectors with a missing coordinate were discarded in that fit.
We matched the forecasts by series, fold, test replicate and
issue day, checking each observed target. The first block of
Table~\ref{esm:bridgeco} uses that intersection.
The earlier fit is a retrospective benchmark. Its shared dimension
could depend on held-out replicates.

\begin{table}[htbp]\centering\small
\caption{One-day sensitivity to the treatment of boundary values.
The paired columns give mean loss per origin. Change is the median
of the within-series percentage changes from the second model
to the first. Wins are out of series with a defined ratio.
The lower blocks use the full current test set.}
\label{esm:bridgeco}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Fit and evaluation & Origins & $J$ & $T$ & Change & Wins\\\midrule
@pair
\midrule
@all
\midrule
Fit and evaluation & Origins & $J_r$ & $T_r$ & Change & Wins\\\midrule
@mem
\bottomrule\end{tabular}
\end{table}

For the current fits, the two limits are the lower cutoffs
for taking logits and for the positive beta likelihood, with
symmetric upper cutoffs. The main specification uses $10^{-5}$
for both. Restoring the earlier limits of $10^{-3}$ and $10^{-6}$
changes the lagged predictors and the distances used to weight
the library. In the residual comparison the logit cutoff also
applies to the error history. We repeated selection and refitting
with the same screened lag pairs and integral validation score.
All outcomes retain their measured values for evaluation.
@warnThe global stage converged for all selected test refits.

On the matched grid comparison the larger relative advantage of
$J$ accompanies a larger increase in the average loss of $T$.
Changing only the evaluation score of the current predictions
has little effect. This check holds selection fixed.
A larger relative gain need not give a lower absolute score.

We also repeated the embedding search with $\tau=1$. On the
@nTau common origins, median changes were $@fix\%$ for unit
spacing and $@free\%$ for the full delay menu. Offering $T$ the
additional half-lives of five and twenty days at each finalist
gave $@wide\%$ for the original $J$ against this extended $T$.
Allowing $J$ also to choose the extra calendar-only fits at
validation gave $@both\%$. These retrospective checks vary one
part of the design at a time. They do not allocate the difference
between studies additively.
'''
    warn='' if not len(warnings) else '''With the earlier limits, one validation fold for the residual
model gave an optimiser warning. The table retains its finite
iterate. Increasing the iteration allowance in that validation
fold restored convergence and changed the selected $\theta$ for
$J_r$ from %s to %s. The median change and win count were
unchanged. ''' % (format(theta['initial'],'g'),format(theta['retry'],'.4f'))
    subs={'warn':warn,
        'old':key(own.loc['older']),'orig':n(own.loc['older'].n),'den':n(own.loc['older'].den),
        'pair':'\n'.join(line(label,matched.loc[x]) for label,x in [
            ('Earlier fit, $S_{39}$','older'),('Earlier limits, $S_{39}$','eps_grid'),('Main limits, $S_{39}$','new_grid'),('Main limits, CRPS','new')]),
        'all':'\n'.join(line(label,own.loc[x]) for label,x in [('Earlier limits, CRPS','eps'),('Main limits, CRPS','new')]),
        'mem':'\n'.join(line(label,mem.loc[(mem.ref=='Tr')&(mem.limits==x)].iloc[0]) for label,x in [('Earlier limits, CRPS','old'),('Main limits, CRPS','main')]),
        'nTau':n(tau.loc['tau'].n),'fix':key(tau.loc['tau']),'free':key(tau.loc['new']),'wide':key(own.loc['time']),'both':key(own.loc['timeBoth'])
    }
    for k,v in subs.items():text=text.replace('@'+k,v)
    (HERE/'ponte.tex').write_text(text,encoding='utf8',newline='\n')
if __name__=='__main__':update()

