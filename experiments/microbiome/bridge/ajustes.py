"""Rerun one-day unpenalised ZIB at tau=1, then with the previous fold-specific E."""
from pathlib import Path
import sys,os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
HERE=Path(__file__).resolve().parent
CODE=HERE.parents[1]/'entrega'/'codigo'
OLD=HERE/'history.zip'
sys.path.insert(0,str(CODE))
from study import choose,series
from design import mask,candidates,partition,data,CFG
SENS=CFG['sensitivity']
import numpy as np,pandas as pd
from zipfile import ZipFile
import time,multiprocessing as mp
def one(job):
    name,fold,trial,old=job
    y,final=series(name,fold,7)
    parts=partition(y,fold,7)
    if trial=='tau':
        top,shared,*_=candidates(y,1,parts,SENS['tau'])
        if not top:return None
    elif trial=='legacy':
        if not np.isfinite(old):return None
        top=[(int(old),1)];shared=mask(y,1,int(old),1)
    masks=[p&shared for p in parts]
    if not all(m.any() for m in masks):return None
    pred,choice,_=choose(y,1,top,masks,[('Z',True,False)],CFG['half_lives'],final=final)
    r,d=np.nonzero(masks[-1])
    meta=dict(serie=name,fold=fold,trial=trial)
    scores=dict(**meta,rep=r+1,day=d+1,y=np.asarray(y[r,d+1]))
    rows=[]
    for model,key in [('J','Z_TS'),('T','Z_TIME'),('G','Z_GLOBAL')]:
        scores[model]=pred[key]['loss']
        rows.append(dict(**meta,top='|'.join(str(e) for e,t in top),model=model,**choice[key]))
    return pd.DataFrame(scores),pd.DataFrame(rows)
def run(trials):
    with ZipFile(OLD) as z:
        f=pd.read_csv(z.open('frentes/bibliografia/e-por-dobra-v1/dobras.csv'))
    assert len(f)==360
    start=time.monotonic()
    with mp.Pool(int(os.environ.get('WORKERS',3))) as pool:
        for trial in trials:
            jobs=[(r.series,r.fold,trial,r.E_nested) for r in f.itertuples()]
            preds,choices=[],[]
            for i,out in enumerate(pool.imap(one,jobs)):
                if out:
                    preds.append(out[0]);choices.append(out[1])
                if i%40==39:print(trial,i+1,len(jobs),round(time.monotonic()-start,1),flush=True)
            pd.concat(preds,ignore_index=True).to_csv(HERE/(trial+'_pred.csv'),index=False)
            pd.concat(choices,ignore_index=True).to_csv(HERE/(trial+'_choices.csv'),index=False)
if __name__=='__main__':run(sys.argv[1:] or ['tau','legacy'])

