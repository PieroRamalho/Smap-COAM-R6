"""Recompute the earlier irrational-mass counterexample with direct decimal quantiles."""
from decimal import Decimal as D,localcontext
from pathlib import Path
from scipy.integrate import quad
from math import sqrt
import csv
def run():
    with localcontext() as ctx:
        ctx.prec=52
        mass=1/D(50).sqrt()
        den=19601;idx=round(den*mass)
        assert den*den-50*idx*idx==1
        step=2*abs(D(idx)/den-mass)
        def Q(v,p):return (max(v-p,D(0))/(1-p)).sqrt()
        def loss(n):
            total=D(0)
            for i in range(1,n+1):
                v=D(i)/(n+1)
                a,b=Q(v,mass),Q(v,mass-step)
                total+=(b-a)*(a+b-2*v)
            return float(total/(step*n))
        nominal=loss(den-1);shifted=loss(den)
        integ=quad(lambda z:2*(z*z-1)*(1/sqrt(50)+(1-1/sqrt(50))*z*z-z),0.,1.)[0]
        assert nominal<0<integ and shifted>0
        out=Path(__file__).resolve().parent/'tables'/'crossing.csv'
        with out.open('w',newline='') as f:
            csv.writer(f).writerows([['levels','step','nominal','shifted','integral'],[den-1,step,nominal,shifted,integ]])
        print(nominal,shifted,integ)
if __name__=='__main__':run()
