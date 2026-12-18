from pathlib import Path
import sys,os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT.parent/'entrega'/'codigo'
P=ROOT/'ponte'
sys.path.insert(0,str(SRC))
import study,design,engine
import pandas as pd, numpy as np
def read(p):return pd.read_csv(p,float_precision='round_trip')
case='WC_X_0063';fold=3
f=read(SRC/'folds.csv')
r=f[(f.k==7)&(f.h==1)&(f.serie==case)&(f.fold==fold)].iloc[0]
pairs=list(dict.fromkeys([(int(r.E),int(r.tau)),(int(r.E2),int(r.tau2))]))
y=design.data()[case]
ok=design.mask(y,1,*pairs[0])&design.mask(y,1,*pairs[-1])
masks=[a&ok for a in design.partition(y,fold,7)]
design.EPS=.001
engine.EPS=.000001
old=read(P/'ma_pred.csv')
new=old.copy()
sel=(old.serie==case)&(old.fold==fold)
assert np.array_equal(old.loc[sel,'day'].to_numpy(),np.flatnonzero(masks[-1][fold])+1)
for opt in (None,{'maxiter':3000,'maxcor':50,'ftol':1.e-10,'maxls':35}):
    pred,ch,log=study.choose(y,1,pairs,masks,[('Z',True,True)],10.,True,opt)
    print('budget',opt)
    for lab,c in [('J','Z_TS'),('T','Z_TIME'),('G','Z_GLOBAL')]:
        err=max(abs(old.loc[sel,lab].to_numpy()-pred[c]['loss']))
        if opt is None:assert err<1e-12
        print(lab,'max abs',err,'decision',ch[c])
        new.loc[sel,lab]=pred[c]['loss']
    print('global success flags',set((k[1],k[2],k[-2]) for k in log))
J=read(P/'eps_pred.csv').groupby('serie').J.mean()
for df in (old,new):
    agg=df.groupby('serie')[['J','T']].mean()
    for item in (agg.J/agg['T'],agg.J/J):
        print('median',100*(item.median()-1),'wins',sum(item<1))

