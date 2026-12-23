"""Hide a tenth of the observed days, fill them by each rule and score the filled values."""
from ajustes import *
import impute
RULES=('median','mean','last')
def check(name,hide):
    y=data()[name];z=np.where(hide,np.nan,y);every=np.ones(y.shape,bool)
    fills=dict(median=impute.recursion(z,every),mean=impute.recursion(z,every,'mean'),last=impute.last(z))
    ok=hide&np.all([np.isfinite(f) for f in fills.values()],axis=0)
    row=dict(serie=name,n=int(ok.sum()))
    for rule,f in fills.items():
        row[rule+'_mae']=np.abs(f[ok]-y[ok]).mean()
        row[rule+'_zero']=((f[ok]==0)==(y[ok]==0)).mean()
    return row
if __name__=='__main__':
    rng=np.random.default_rng(22122026);rows=[]
    for name,y in data().items():
        # The first day of a replicate has no past and is never hidden.
        hide=np.isfinite(y)&(rng.random(y.shape)<.1);hide[:,0]=False
        rows.append(check(name,hide))
    pd.DataFrame(rows).to_csv(HERE/'hidden.csv',index=False)
