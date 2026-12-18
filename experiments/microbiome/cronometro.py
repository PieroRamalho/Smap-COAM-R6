from design import *
from time import perf_counter
import sys
def run(full=False):
    name=meta.serie.iloc[0]
    y=data()[name]
    tr,va,*_=partition(y,0,7)
    rows=[]
    for e,tau in [(20,1),(6,3)]:
        ok=mask(y,1,e,tau)
        print('Entrada',name,e,tau,(ok&tr).sum(),(ok&va).sum(),flush=True)
        row=dict(serie=name,fold=0,h=1,E=e,tau=tau,train=(ok&tr).sum(),validation=(ok&va).sum())
        if full:
            from engine import Fit
            for ma in [False,True]:
                t=perf_counter()
                f=Fit(y,1,e,tau,ok&tr,ok&va,True,ma)
                row['global_ma'+str(int(ma))]=perf_counter()-t
                t=perf_counter()
                pred=f.predict(1.,10.,0.,full=True)
                row['local_ma'+str(int(ma))]=perf_counter()-t
        else:
            for method in [fast,simplex]:
                t=perf_counter()
                for _ in range(50):method(y,1,e,tau,ok&tr,ok&va)
                row[method.__name__]=(perf_counter()-t)/50
        rows.append(row)
    frame=pd.DataFrame(rows)
    print(frame.to_string(index=False))
    frame.to_csv(D/('timing_model.csv' if full else 'timing_screen.csv'),index=False)
if __name__=='__main__':run('--full' in sys.argv)

