"""Replay the daily fixed-library experiment using five pre-test tuning windows."""
import os
for var in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
from pathlib import Path
from hashlib import sha256
import sys,multiprocessing as mp,time,platform,json
OUT=Path(__file__).resolve().parent
SRC=OUT.parents[1]/'entrega'/'codigo'
sys.path.insert(0,str(SRC))
import energy as e
import pandas as pd
import scipy
import numpy as np
WINDOWS=[(a,b+1) for a,b in e.CFG['validation_windows']]
JOBS=[(a,b,h) for a,b in WINDOWS for h in reversed(e.CFG['daily_horizons'])]
def run(job):
    tic=time.monotonic()
    a,b,h=job
    folder=OUT/'runs'/f'{a}_{b-1}_{h}'
    folder.mkdir(exist_ok=True,parents=True)
    dates,y=e.read_energy(False)
    t=np.arange(len(dates))
    ok=dates.weekday==0
    beg,end=[dates.get_loc(f'{yr}-01-01') for yr in (a,b)]
    cut=dates.get_loc(e.CFG['test_start'])
    parts=[(ok&m)[None,:] for m in [t+h<=beg,(t>=beg)&(t+h<=end),t+h<=cut,t>=cut]]
    if f'{a}-01-01'==e.CFG['daily_validation_start'] and f'{b}-01-01'==e.CFG['test_start']:
        assert all(np.array_equal(x,y0) for x,y0 in zip(parts,e.cal(dates,h,False)))
    top,common,rows,n,nv=e.candidates(y,h,parts,e.CFG['daily_tau'])
    assert top
    pd.DataFrame([dict(E=i,tau=j,loss=l,finalist=int((i,j) in top)) for l,i,j,_ in rows]).to_csv(folder/'screen.csv',index=False)
    masks=[m&common for m in parts]
    tr,va,lib,test=(np.flatnonzero(x) for x in masks)
    assert tr.max()+h<=beg<=va.min() and va.max()+h<=end<=cut<=test.min() and lib.max()+h<=cut
    info=dict(window=f'{a}-{b-1}',h=h,n_train=len(tr),n_tune=len(va),n_refit=len(lib),n_test=len(test),
              train_through=str(dates[tr.max()+h].date()),val_start=str(dates[va.min()].date()),
              val_through=str(dates[va.max()+h].date()),refit_through=str(dates[lib.max()+h].date()),
              test_start=str(dates[test.min()].date()),test_through=str(dates[test.max()+h].date()))
    extra=dict(date=dates[test+h].strftime('%Y-%m-%d'),issue=dates[test].strftime('%Y-%m-%d'))
    e.persist(folder,dict(serie='daily',h=h,k=1,fold=0),y,h,top,masks,[('B',False,False),('BM',False,True)],e.CFG['daily_half_lives'],extra,e.OPT)
    print(job,top,len(va),len(test),round(time.monotonic()-tic,2),flush=True)
    return info

if __name__=='__main__':
    files=[SRC/n for n in ('energy.py','engine.py','study.py','design.py','ear.csv')]+[OUT/'protocolo.md',OUT/'years.py']
    meta={'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,
          'workers':int(os.environ.get('WORKERS',4)),'seed':'deterministic','sha256':{f.name:sha256(f.read_bytes()).hexdigest() for f in files}}
    (OUT/'versions.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    with mp.Pool(meta['workers']) as pool:
        report=pool.map(run,JOBS,chunksize=1)
    pd.DataFrame(report).to_csv(OUT/'calendar.csv',index=False)

