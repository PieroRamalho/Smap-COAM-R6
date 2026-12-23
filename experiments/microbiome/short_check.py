from study import *
from types import SimpleNamespace
from evaluate import signed,O,read
def check(row):
    n,f,h=row.serie,int(row.fold),int(row.h)
    y,final=series(n,f,3)
    top=[(int(row.E),int(row.tau)),(int(row.E2),int(row.tau2))]
    common=mask(y,h,*top[0])&mask(y,h,*top[1])
    masks=[common&p for p in partition(y,f,3)]
    return persist(D/'short_check'/f'{n}_{f}_{h}_3',dict(serie=n,fold=f,h=h,k=3),y,h,top,masks,
                   [('B',False,False)],CFG['half_lives'],optimizer={'maxiter':3000,'maxcor':50,'ftol':1e-10,'maxls':35},final=final)
if __name__=='__main__':
    rows=read(D/'folds.csv').query('ncand>0 and test>0 and k==3')
    jobs=[SimpleNamespace(**d) for d in rows.to_dict('records')]
    launch(jobs,check,D/'short_check',int(os.environ.get('WORKERS',4)))
    x=read(D/'short_check/choices.csv').query('model=="B_TS"')
    a=read(D/'short_check/test.csv')
    b=read(D/'micro/test.csv')
    def ratio(df):
        g=df.query('h==1').groupby('serie')
        return 100*(g.B_ANCHOR.mean()/g.B_TS.mean()-1)
    r=ratio(a);large=ratio(b.query('k==7'))
    out=dict(n=len(x),fail=((x.validopt==0)|(x.testopt==0)).sum(),H1b=r.median(),p=signed(r),H1c=(r<large).sum())
    print(out)
    pd.DataFrame([out]).to_csv(O/'short_check.csv',index=False)

