"""Check archived targets and write the manuscript's boundary-sensitivity comparison."""
from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent
def read(p):return pd.read_csv(p,float_precision='round_trip')
key=['serie','fold','rep','day']
base=read(root.parent/'entrega/codigo/micro/test.csv').query('h==1 and k==7').set_index(key).sort_index()
assert len(base)==13556 and base.index.is_unique
new=base[['Z_TS','Z_TIME','ZM_TS','ZM_TIME']].copy()
new.columns=['J','T','Jr','Tr']
alt=pd.DataFrame(index=base.index)
for arm,suffix in [('ma','r'),('eps','')]:
    tab=read(root/'ponte'/(arm+'_pred.csv')).set_index(key).sort_index()
    assert tab.index.equals(base.index)
    np.testing.assert_allclose(tab.y,base.y,rtol=0,atol=1e-15)
    for m in ['J','T']:alt[m+suffix]=tab[m]
m=[]
for label,df in [('main',new),('alt',alt)]:
    means=df.groupby(level='serie').mean()
    for x,y,k in [('J','T','State'),('Jr','Tr','Residual'),('Jr','J','Memory')]:
        delta=100*(means[x]/means[y]-1)
        m.append([label,k,x,y,len(df),len(delta),int((delta<0).sum()),delta.median(),df[x].mean(),df[y].mean()])
r=pd.DataFrame(m,columns='setting contrast first second n targets wins median loss1 loss2'.split())
r.to_csv(root/'diagnosticos/limites.csv',index=False)
a=r[r.setting=='alt'].set_index('contrast')
v=r[r.setting=='main'].set_index('contrast')
get=lambda df,k,col:df.loc[k,col]
def f(k,col,fmt='.2f',df=a):return format(get(df,k,col),fmt)
t=r"""\paragraph{How the representation of zeros changes the contrast.}
A measured zero contributes to the Bernoulli likelihood exactly.
Its coordinate in the delay vector, however, depends on the finite
value assigned to its logit. We repeated the one-day fits on the
same \origOne{} origins using bounds of $10^{-3}$ and $1-10^{-3}$
for the logit and $10^{-6}$ and $1-10^{-6}$ for positive responses
in the beta likelihood. These were the conventions of the earlier
analysis. The primary implementation uses $10^{-5}$ and $1-10^{-5}$
for both operations. Neither calculation changes the scored targets.

Under the alternative convention, the median change for $J$ against
$T$ was $"""+f('State','median')+r"""\%$ ("""+f('State','wins','d')+r""" wins) and that for
$J_r$ against $T_r$ was $"""+f('Residual','median')+r"""\%$ ("""+f('Residual','wins','d')+r""" wins).
The direction persisted, but the magnitude depended on how the
boundary entered the regressions. The mean CRPS pooled over origins
fell from """+f('State','loss1','.6f',v)+' to '+f('State','loss1','.6f')+r""" for $J$, and from
"""+f('State','loss2','.6f',v)+' to '+f('State','loss2','.6f')+r""" for $T$. The smaller
relative gain therefore accompanied better absolute forecasts for
both procedures, especially the time-only reference. Online
Resource~1 compares the two designs on shared origins and examines
the roles of delay spacing and scoring.
"""
(root/'artigo/limits.tex').write_text(t,encoding='utf8',newline='\n')
(root/'artigo/bound.tex').write_text(r'\newcommand{\altStateGain}{'+format(-a.loc['Residual','median'],'.2f')+'}\n',encoding='utf8',newline='\n')
print(r.round(6).to_string(index=False))

