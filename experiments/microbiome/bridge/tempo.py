"""A stronger calendar-only comparison. Also permit a separate earlier clipping constant."""
from ajustes import *
from engine import Fit
import engine,design
# Trials that repeat the selection. Each one has its own pool, so the module values do not leak.
REFIT=('clip','eps','ma','presence','presence_ma','presence_eps','presence_eps_ma')
def one(job):
    name,fold,pairs,trial=job
    if trial=='clip':design.EPS=engine.EPS=SENS['clip_epsilon']
    if trial in ('eps','ma','presence_eps','presence_eps_ma'):
        design.EPS,engine.EPS=SENS['logit_epsilon'],SENS['positive_epsilon']
    engine.PRESENCE=trial.startswith('presence')
    y,final=series(name,fold,7)
    ok=mask(y,1,*pairs[0])&mask(y,1,*pairs[-1])
    masks=[v&ok for v in partition(y,fold,7)]
    tr,va,li,te=masks
    r,d=np.nonzero(te)
    meta=dict(serie=name,fold=fold,trial=trial)
    out=dict(**meta,rep=r+1,day=d+1,y=np.asarray(y[r,d+1]))
    if trial in REFIT:
        pred,dec,_=choose(y,1,pairs,masks,[('Z',True,trial.endswith('ma'))],CFG['half_lives'],final=final)
        choices=[]
        for k,v in [('J','Z_TS'),('T','Z_TIME'),('G','Z_GLOBAL')]:
            out[k]=pred[v]['loss']
            choices.append(dict(**meta,model=k,**dec[v]))
        return pd.DataFrame(out),pd.DataFrame(choices)
    assert engine.EPS==CFG['positive_epsilon'] and design.EPS==CFG['logit_epsilon']
    scores=[]
    for e,tau in pairs:
        f=Fit(y,1,e,tau,tr,va,True,False)
        for h in SENS['half_lives']:
            s=f.predict(0,h,0)['loss'].mean()
            scores.append((s,e,tau,h))
    orig=min(s for s in scores if s[-1] in CFG['half_lives'])
    old=pd.read_csv(CODE/'micro'/f'{name}_{fold}_1_7'/'choices.csv',float_precision='round_trip').set_index('model')
    o=old.loc['Z_TIME'];j=old.loc['Z_TS']
    assert orig[1:]==(o.E,o.tau,o.H) and abs(orig[0]-o.val)<1e-12,(orig,o)
    s,e,tau,h=min(scores)
    f=Fit(final,1,e,tau,li,te,True,False)
    val=f.predict(0,h,0)
    out.update(T=val['loss'],Jtake=s<j.val)
    return pd.DataFrame(out),pd.DataFrame([dict(**meta,E=e,tau=tau,H=h,val=s,old_H=o.H,old_val=o.val,Jtake=s<j.val,success=f.success)])
def run(trials):
    f=pd.read_csv(CODE/'folds.csv').query('h==1 and k==7 and ncand>0 and test>0')
    assert len(f) and not f.duplicated(['serie','fold']).any()
    start=time.monotonic()
    for trial in trials:
        with mp.Pool(int(os.environ.get('WORKERS',3))) as pool:
            jobs=[(r.serie,r.fold,list(dict.fromkeys([(int(r.E),int(r.tau)),(int(r.E2),int(r.tau2))])),trial) for r in f.itertuples()]
            dfs=[];choices=[]
            for i,(t,c) in enumerate(pool.imap(one,jobs)):
                dfs.append(t);choices.append(c)
                if i%40==39:print(trial,i+1,round(time.monotonic()-start,1),flush=True)
            pd.concat(dfs,ignore_index=True).to_csv(HERE/(trial+'_pred.csv'),index=False)
            pd.concat(choices,ignore_index=True).to_csv(HERE/(trial+'_choices.csv'),index=False)
if __name__=='__main__':run(sys.argv[1:] or ['time',*REFIT])

