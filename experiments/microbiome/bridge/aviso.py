"""One flagged validation library. Preserve the first run and the test-stage optimiser."""
from tempo import one,HERE,CODE,pd,np
import study
from unittest.mock import patch
def run():
    if (pd.read_csv(HERE/'ma_choices.csv').validopt!=0).all():
        print('No validation warning to retry');return
    f=pd.read_csv(CODE/'folds.csv').query('h==1 and k==7 and ncand>0 and test>0')
    s='WC_X_0063';b=3
    r=f[(f.serie==s)&(f.fold==b)].iloc[0]
    job=(s,b,list(dict.fromkeys([(int(r.E),int(r.tau)),(int(r.E2),int(r.tau2))])),'ma')
    orig=study.Fit
    rec=[]
    def make(y,h,e,tau,tr,va,zib,ma,opt):
        stage='validation' if len(np.unique(np.nonzero(tr)[0]))==6 else 'test'
        if stage=='validation':opt={'maxiter':3000,'maxcor':50,'ftol':1e-10,'maxls':35}
        obj=orig(y,h,e,tau,tr,va,zib,ma,opt)
        rec.append(dict(stage=stage,E=e,tau=tau,maxiter=opt['maxiter'] if opt else 130,success=int(obj.success)))
        return obj
    cols=['serie','fold','rep','day']
    def read(p):return pd.read_csv(HERE/(p+'.csv'),float_precision='round_trip')
    def cond(d):return (d.serie==s)&(d.fold==b)
    before=read('ma_choices');old=read('ma_pred')
    assert (before.loc[cond(before),'validopt']==0).all()
    with patch.object(study,'Fit',make):
        test,dec=one(job)
    history=pd.DataFrame(rec)
    print(history.to_string(index=False));history.to_csv(HERE/'retry_fits.csv',index=False)
    choices=pd.concat([before.loc[cond(before)].assign(run='initial'),dec.assign(run='retry')])
    print(choices[['run','model','E','tau','theta','H','val','validopt','testopt']].to_string(index=False))
    choices.to_csv(HERE/'retry_choices.csv',index=False)
    test.to_csv(HERE/'retry_pred.csv',index=False)
    a=old[cond(old)].set_index(cols)
    a2=test.set_index(cols).loc[a.index]
    assert np.array_equal(a2.y,a.y)
    print('test rows',len(a),'max loss change',(a[['T','J','G']]-a2[['T','J','G']]).abs().max().to_dict())
    z=read('eps_pred').groupby('serie')['J'].mean()
    agg=[]
    for label,df in [('initial',old),('retry',pd.concat([old[~cond(old)],test]))]:
        g=df.groupby('serie').mean(numeric_only=True)
        for ref,v in [('Tr',g['T']),('J',z)]:
            x=(100*(g['J']/v-1))
            agg.append(dict(run=label,ref=ref,median=x.median(),win=(x<0).sum(),n=len(df)))
    out=pd.DataFrame(agg)
    print(out.to_string(index=False));out.to_csv(HERE/'retry_summary.csv',index=False)
if __name__=='__main__':run()

