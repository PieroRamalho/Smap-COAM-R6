"""Build all result tables and text macros from saved predictions, with no hand-entered estimates."""
from evaluate import *
A=D.parent/'artigo';S=D.parent/'suplemento'
def tab(folder,key,rows):
    (folder/(key+'.tex')).write_text(''.join(' & '.join(map(str,r))+r' \\'+'\n' for r in rows),encoding='utf8')
def F(x,k=2):return f'{x+0 if round(x,k)!=0 else 0:.{k}f}'
def pct(x):return '$'+F(x)+r'\%$'
def pv(p):return '$<0.001$' if p<.001 else F(p,3)
ns={}
def add(name,v):ns[name]=v
def write():
    text=''.join('\\newcommand{\\'+name+'}{'+str(v)+'}\n' for name,v in ns.items())
    for root in (A,S,D.parent):(root/'numbers.tex').write_text(text,encoding='utf8')
def main():
    ex=read(O/'crossing.csv').iloc[0]
    add('levelsA',f'{int(ex.levels):,}');add('levelsB',f'{int(ex.levels)+1:,}')
    for field in ['nominal','shifted','integral']:add('slope'+field,F(ex[field],5))
    x=read(O/'example.csv').iloc[0]
    for name,key in [('exDay','day'),('exE','E'),('exTau','tau')]:add(name,int(x[key]))
    add('exTheta',F(x.theta));add('exM',F(x.m,1))
    sim=read(O/'simulation.csv')
    rows=[];control=[]
    for law in ('G','T','S','TS','M'):
        model='B' if law=='M' else 'Z'
        z=sim[(sim.k==7)&(sim.law==law)].set_index('model')
        def modelset(prefix):
            return [prefix+'_'+b for b in ['GLOBAL','TIME','LOCAL','TS']]
        idx=modelset(model)+modelset(model+'M')
        rows.append([law,F(z.oracle.iloc[0],5)]+[F(z.loc[k,'excess']) for k in idx])
        control.append([law]+[F(z.loc[k,'excess']) for k in ['linear','SMAP','B_TS',model+'_TS',model+'_ANCHOR',model+'M_TS',model+'M_ANCHOR']])
    tab(A,'laws',rows);tab(S,'laws_control',control)
    m=read(D/'simulation/test.csv').query("k==7 and serie=='M'").groupby('fold').mean(numeric_only=True)
    add('panels',len(m))
    for a,b,name in [('B_LOCAL','B_GLOBAL','LocalAR'),('B_LOCAL','BM_GLOBAL','AgainstMA'),('BM_LOCAL','BM_GLOBAL','LocalMA'),('BM_GLOBAL','B_GLOBAL','GlobalMA')]:
        v=m[a]-m[b];add('change'+name,F(v.mean()*1e4,2));add('error'+name,F(v.sem()*1e4,2));add('wins'+name,(v<0).sum())
    quad=read(O/'oracle_distance.csv')
    for model,name in [('B_GLOBAL','Gar'),('B_LOCAL','Lar'),('BM_GLOBAL','Gma'),('BM_LOCAL','Lma')]:
        val=quad[(quad.model==model)&(quad.degree==512)].distance.mean()
        add('dist'+name,F(val*1e4,2))
    add('diffQuad',F(quad.pivot(index=['panel','model'],values='distance',columns='degree').diff(axis=1)[512].abs().max()*1e8,2))
    c=read(O/'contrasts.csv')
    z=c[(c.k==7)&(c['sub']=='all')].set_index(['first','second','h'])
    def C(a,b,h):return z.loc[a,b,h]
    pairs=[('Z_TIME','Z_GLOBAL','T','G'),('Z_LOCAL','Z_GLOBAL','L','G'),('Z_TS','Z_TIME','J','T'),
           ('ZM_GLOBAL','Z_GLOBAL','G_r','G'),('Z_LOCAL','ZM_GLOBAL','L','G_r'),('ZM_LOCAL','Z_LOCAL','L_r','L'),
           ('ZM_TS','Z_TS','J_r','J'),('ZM_TS','ZM_TIME','J_r','T_r'),('ZM_LOCAL','ZM_GLOBAL','L_r','G_r')]
    rows=[]
    for x,y,l,r in pairs:
        row=[f'{l} vs {r}'.replace(l+' vs '+r,'$'+l+'$ vs $'+r+'$')]
        for h in [1,3,7]:
            v=C(x,y,h)
            row+=[f'${v.pct:+.2f}$',int(v.win)]
        rows.append(row)
    tab(A,'micro_contrasts',rows)
    for h,name in [(1,'One'),(3,'Three'),(7,'Seven')]:
        for a,b,label in [('Z_TS','Z_TIME','State'),('ZM_TS','ZM_TIME','StateMA'),('ZM_TS','Z_TS','Mem'),('ZM_GLOBAL','Z_GLOBAL','GlobalMem')]:
            v=C(a,b,h);add(label+name,pct(v.pct));add('wins'+label+name,int(v.win));add('gain'+label+name,F(-v.pct))
        v=C('Z_TS','Z_TIME',h)
        add('orig'+name,f'{int(v.n):,}');add('DM'+name,int(v.good))
    add('numberASV',int(C('Z_TS','Z_TIME',1).nseries))
    add('newGroup',pct(c[c['sub']=='C'].pct.iloc[0]))
    add('seriesRare',int(c[c['sub']=='many'].nseries.iloc[0]))
    add('diffRare',pct(c[c['sub']=='many'].pct.iloc[0]))
    add('pRare',pv(c[c['sub']=='many'].p.iloc[0]))
    add('diffFew',pct(c[c['sub']=='few'].pct.iloc[0]))
    scope=read(D/'folds.csv')
    eligible=scope.query('test>0 and ncand>0')
    add('allFolds',len(scope));add('eligibleFolds',len(eligible));add('validSeven',int((eligible.k==7).sum()))
    add('maxFeasible',int(eligible.loc[eligible.k==7,'maxE'].max()))
    add('maxShort',int(eligible.loc[eligible.k==3,'maxE'].max()))
    add('totalLarge',f"{int(eligible[eligible.k==7].test.sum()):,}")
    selection=read(O/'selection.csv')
    rows=[];sub=[]
    for tag,method in [('Z_TS','J'),('ZM_TS','J_r')]:
        for h in [1,3,7]:
            u=selection[(selection.model==tag)&(selection.h==h)].iloc[0]
            rows.append([f'${method}$',h,u.n,int(u.emed),u.edge,u.lag,u.state,u.ceiling,F(u.support,1)])
            sub.append([f'${method}$',h,u.n,u.equal,u.at20,u.short,u.fallback,u.converged])
    tab(A,'chosen',rows);tab(S,'support',sub)
    a=read(O/'grid_diagnosis.csv');add('nFlip',int(a.conflict.sum()));add('nTied',int(a.grid_tie.sum()))
    hyp=json.loads((O/'hypotheses.json').read_text())
    add('betterShort',hyp['H1c_gain'])
    g=read(O/'coverage.csv').set_index('h')
    calibration=read(O/'cover_free.csv').groupby(['model','h']).pct.median()
    for model,key in [('J','Local'),('Jr','Residual'),('FREE','Free')]:
        for h,end in [(1,'One'),(3,'Three'),(7,'Seven')]:add('cover'+key+end,pct(calibration[model,h]))
    for h,suffix in [(1,'One'),(3,'Three'),(7,'Seven')]:add('covered'+suffix,pct(g.loc[h,'med']))
    a=read(O/'removal.csv')
    tab(S,'anchor',[[{'SELECT':'Family search','B_ANCHOR':'Beta','Z_ANCHOR':'ZIB','ZM_ANCHOR':'ZIB with MA'}[v['first']],v.h,f'{v.used}/{v.folds}',F(v.pct),F(v.allpct),F(v['tail']),f'{v.win}/{v.tie}/{v.loss}'] for _,v in a[a.stratum=='all'].iterrows()])
    for tag,key in [('all','All'),('low','Low'),('E5','High')]:
        b=a[(a.stratum==tag)&(a['first']=='SELECT')].set_index('h')
        for h,end in [(1,'One'),(3,'Three'),(7,'Seven')]:
            add('anchor'+key+end,pct(b.loc[h,'allpct']));add('n'+key+end,int(b.loc[h,'folds']))
    sh=c[(c['first']=='B_ANCHOR')&(c.k==3)&(c.h==1)].iloc[0]
    add('shortMedian',pct(sh.pct));add('shortP',pv(sh.p))
    stats=read(D/'micro/choices.csv')
    add('shortFlags',len(stats[(stats.k==3)&(stats.model=='B_TS')&((stats.validopt==0)|(stats.testopt==0))]))
    if (O/'short_check.csv').exists():
        short=read(O/'short_check.csv').iloc[0]
        add('shortAgain',pct(short.H1b));add('shortCount',int(short.H1c));add('shortFailures',int(short.fail))
    else:
        for n in ['shortAgain','shortCount','shortFailures']:add(n,'pending')
    en=read(O/'energy.csv').set_index('h')
    tab(A,'energy_scores',[[('Month' if h==1 else f'{h} d'),int(en.loc[h,'n'])]+[F(100*en.loc[h,k],3) for k in ['B_GLOBAL','B_TIME','B_LOCAL','B_TS','BM_GLOBAL','BM_LOCAL','BM_TS','classical']] for h in (1,7,30,60)])
    ref=read(D/'ribeiro/means.csv').set_index(['family','q'])
    rows=[]
    for name,k in [(r'$\beta$','BARMA'),('Kumaraswamy','KARMA'),('Unit Burr XII','UBXII')]:
        ar,ma=(ref.loc[(k,q),'mean_crps'] for q in [0,1])
        rows.append([name,F(ar,6),F(ma,6),pct(100*(ma/ar-1))])
    tab(A,'seasonal',rows)
    add('nMonth',int(en.loc[1,'n']))
    ec=read(D/'energy_v2/choices.csv')
    assert (ec.testopt==1).all() and (ec.validopt==1).all()
    stats=[]
    for h in (1,7,30,60):
        folder=D/'energy_v2'/('monthly_1' if h==1 else 'daily_'+str(h))
        sc=read(folder/'screen.csv')
        sx=sc.loc[sc.rho.idxmax()]
        for model in ('B_TS','BM_TS'):
            w=ec[(ec.h==h)&(ec.model==model)].iloc[0]
            stats.append(['Month' if h==1 else f'{h} d','AR' if model=='B_TS' else 'MA',w.E,w.tau,F(w.theta,3),int(w.H) if w.H else r'$\infty$',F(w.m,1),f'{int(sx.E)}, {int(sx.tau)}'])
    tab(S,'energy_settings',stats)
    hist=read(D/'ribeiro/reference.csv').query('h==10')
    tab(S,'ribeiro',[[r.family,F(r.mse,6),F(r.mape_pct)] for r in hist.itertuples()])
    for path,name in [('recursive','Chosen'),('recursive_fixed','Fixed')]:
        v=read(D/'energy_v2/monthly_1'/(path+'.csv'))
        assert (v.D_ok==1).all() and (v.frozen_ok==1).all()
        for k,lab in [('A','A'),('D','D'),('frozen','F')]:add('rec'+name+lab,F(v[k].mean(),6))
    add('timeLong',pct(100*(en.loc[60,'B_TIME']/en.loc[60,'B_GLOBAL']-1)))
    add('timeLongControl',pct(100*(en.loc[60,'B_ANCHOR']/en.loc[60,'B_TS']-1)))
    add('controlMonth',pct(100*(en.loc[1,'B_ANCHOR']/en.loc[1,'B_TS']-1)))
    if (O/'free_comparisons.csv').exists() and 'H3' in hyp:
        free=read(O/'free_comparisons.csv').set_index(['method','h'])
        names=['Persistence','Climatology',r'$\beta$AR','LN-AR','ZIB-AR','Classical S-map','Linear S-map','GP-EDM','GP-EDM with day','cLV','Boosting']
        rows=[];rowsS=[]
        for k,label in zip(REFS,names):
            row=[label];srow=[label]
            for h in (1,3,7):
                u=free.loc[(k,h)]
                row.extend([F(u.pct),int(u.wins)])
                v=C('SELECT',k,h)
                srow.extend([F(v.pct),pv(v.p)])
            rows.append(row);rowsS.append(srow)
        tab(A,'benchmarks',rows);tab(S,'benchmark_h',rowsS)
        for h,name in [(1,'One'),(3,'Three')]:
            add('freeSmap'+name,pct(free.loc[('SMAP',h),'pct']))
            add('oldSmap'+name,pct(C('SELECT','SMAP',h).pct))
        if not hyp['H3']:print('H3 is no longer met: revise the sentence in Online Resource 1')
    else:
        for folder,key in [(A,'benchmarks'),(S,'benchmark_h')]:tab(folder,key,[[r'\multicolumn{7}{c}{Comparison still running}']])
        for key in ('freeSmapOne','freeSmapThree','oldSmapOne','oldSmapThree'):add(key,'pending')
    write()
if __name__=='__main__':main()

