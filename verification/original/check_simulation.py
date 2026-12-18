"""Independent deterministic checks on a fixed sample of complete simulation outputs.

Read-only. Does not import the study, refit the local beta model or choose panels
by their scores. Run this file with Python and NumPy, pandas, SciPy.
"""
from pathlib import Path
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import hashlib
import sys
import numpy as np
import pandas as pd
from scipy.special import expit, logit, betainc, betaincc, gammaln, ndtr
from scipy.integrate import quad
from scipy.spatial.distance import cdist
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "simulation"
SOURCE = Path(__file__).resolve().parent / "sim_metodo.py"
SOURCE_HASH = "42bb99534d93fb9514554188d3ec1d4cd4de5156a76a803af1a5320dd72c7093"
THETA = [i/10 for i in range(1,21)] + [2.5,3.,4.,5.,6.,8.,10.]
LAWS = ("G","T","S","TS","M")
SAMPLE = (0,1)
MODES = ("GLOBAL","TIME","LOCAL","TS","ANCHOR")
MAX = defaultdict(float)
N = defaultdict(int)


def compare(what,x,y,tol):
    a,b = np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    err = np.max(np.abs(a-b))
    if not np.isfinite(err) or err>tol:
        raise AssertionError((what,err,tol))
    MAX[what] = max(MAX[what],float(err))
    N[what] += a.size


def generate(law,panel):
    """Rebuild eight paths. The calendar in the simulation DGP is zero based."""
    random = np.random.default_rng(18122026+1000*LAWS.index(law)+panel)
    y,p,m,r = (np.empty((8,110)) for _ in range(4))
    def location(t,u):
        if law in ("G","M"):
            return -1.9
        if law=="S":
            # Equivalent to -2.9 + 2*expit(3*(u+2)), preserving operation order.
            return -2.9+2*expit(3*(u+2.9-.9))
        sig = expit((t-45.)/8.)
        if law=="T":
            return -2.9+2.*sig
        base = -3.7+1.6*sig
        return base+2*expit(3*(u-base-.9))
    for rep in range(8):
        init = location(0,-1.9)+random.normal(0,.4)
        logits = [init,init]
        previous_eta = None
        previous_y = 0.
        for pos in range(140):
            t = max(0,pos-30)
            a,b = logits[-1],logits[-2]
            c = location(t,a)
            e = a-previous_eta if previous_y>0 else 0.
            eta = c+.4*(a-c)+.1*(b-c)
            if law=="M":
                eta += .55*e
            pi = 0. if law=="M" else expit(-2.-.35*(a+1.9))
            mu = expit(eta)
            atom = random.random()<pi
            obs = 0. if atom else random.beta(60*mu,60*(1-mu))
            if pos>=30:
                y[rep,t],p[rep,t],m[rep,t],r[rep,t]=obs,pi,mu,e
                if not atom and obs in (0.,1.):
                    N["beta_endpoint_draws"] += 1
            logits.append(float(logit(min(1.-1.e-5,max(1.e-5,obs)))))
            previous_y,previous_eta = obs,eta
    if law=="M":
        # Independently check the MA recurrence on every non-initial row.
        u = logit(np.clip(y,1e-5,1-1e-5))
        compare("MA residual shifted one day",r[:,1:],u[:,:-1]-logit(m[:,:-1]),1.e-11)
        compare("M logit equation",logit(m[:,2:]),-.95+.4*u[:,1:-1]+.1*u[:,:-2]+.55*r[:,2:],1.e-11)
    return y,p,m,r


def beta_score(y,p,mu,phi):
    # Survival functions for the absolute error. Gamma duplication for dispersion.
    a,b = mu*phi, (1.-mu)*phi
    absolute = y-mu+2*(mu*betaincc(a+1,b,y)-y*betaincc(a,b,y))
    half = np.exp(gammaln(a+.5)-gammaln(a)+gammaln(b+.5)-gammaln(b)
                  +gammaln(phi)-gammaln(phi+.5))/np.sqrt(np.pi)/phi
    return p*y+(1-p)*(absolute-p*mu-(1-p)*half)


def integrate_score(y,pi,mu,phi):
    """Direct integral of squared CDF errors, split at the observation."""
    a,b = mu*phi,(1-mu)*phi
    def cdf(x):
        return pi+(1-pi)*betainc(a,b,x)
    knots = np.unique(np.clip([0.,1.,y,mu,*[10.**-k for k in (1,2,4,6,8,10)]],0,1))
    return sum(quad(lambda x:(cdf(x)-int(l>=y))**2,l,u,
                    epsabs=2.e-12,epsrel=1.e-11,limit=120)[0]
               for l,u in zip(knots[:-1],knots[1:]))


def normal_score(y,loc,sd):
    # Evaluate the definition by fixed Gauss-Legendre integration in z=(x-loc)/sd.
    # Replace the exterior beyond +/-10 by its limiting value.
    def below(z0,z1):
        # Integral of Phi(z)^2 between z0 and z1
        core = np.clip(np.array([z0,z1]),-10.,10.)
        x=(core[0]+core[1])/2
        dx=(core[1]-core[0])/2
        nodes = x[:,None]+dx[:,None]*Q
        return ((ndtr(nodes)**2)@W)*dx+np.maximum(0,z1-10)-np.maximum(0,z0-10)
    sd = np.maximum(1.e-9,sd)
    return sd*(below(-loc/sd,(y-loc)/sd)+below((loc-1)/sd,(loc-y)/sd))


Q,W = np.polynomial.legendre.leggauss(80)


def classical(y,rep,library,theta):
    # Direct weighted least squares on rows (pinv of the squared system is not used).
    reg = y[library,1:-1].ravel()
    X = np.column_stack((np.ones(reg.size),reg,y[library,:-2].ravel()))
    response = y[library,2:].ravel()
    query = np.column_stack((np.ones(54),y[rep,1:-1:2],y[rep,0:-2:2]))
    d = cdist(query[:,1:],X[:,1:])
    d /= d.mean(1,keepdims=True)
    mult = np.exp(-theta*d)
    loc,sd=[],[]
    for x,v in zip(query,mult):
        coef = np.linalg.lstsq(X*v[:,None],response*v,rcond=1.e-6)[0]
        loc.append(coef@x)
        sd.append(np.sqrt(np.average((response-X@coef)**2,weights=v**2)))
    return normal_score(y[rep,2::2],np.asarray(loc),np.asarray(sd))


def restrictions(table,key):
    sub = table
    if key!="ANCHOR":
        sub = sub[sub.lam==0]
    if key in ("GLOBAL","TIME"):
        sub = sub[sub.theta==0]
    if key in ("GLOBAL","LOCAL"):
        sub = sub[sub.H==0]
    return sub.sort_values(["CRPS","E","tau","theta","H","lam"]).iloc[0]


def verify(law,panel,k,arrays):
    y,p,mu,r = arrays
    path=BASE/f"{law}_{panel}_{k}"
    assert (path/"ok").is_file(), f"Not complete: {path}"
    def read(name):
        return pd.read_csv(path/(name+".csv"),float_precision="round_trip")
    test,choices,val = read("test"),read("choices").set_index("model"),read("validation")
    assert len(test)==54 and test.rep.eq(1).all() and test.serie.eq(law).all()
    assert test.fold.eq(panel).all() and test.k.eq(k).all() and test.h.eq(1).all()
    assert test.day.to_list()==list(range(2,110,2))
    target,pi,m,shock = [v[0,2::2] for v in arrays]
    for name,reg in [("y",target),("true_p",pi),("true_mu",m),("resid",shock)]:
        compare(name,test[name],reg,1.e-12)
    compare("oracle duplicated gamma",test.oracle,beta_score(target,pi,m,60.),2.e-11)
    for j in range(len(test)):
        compare("oracle CDF integral",test.oracle.iloc[j],integrate_score(target[j],pi[j],m[j],60.),2.e-9)

    families = {"B","BM"} if law=="M" else ({"B","Z","ZM"} if k==7 else {"B","Z"})
    menu={f"{family}_{mode}" for family in families for mode in MODES}
    assert set(val.family)==families
    assert set(choices.index)==menu|({"SELECT"} if law!="M" else set())
    assert val.E.eq(2).all() and val.tau.eq(1).all()
    assert val.theta.between(0,10).all() and val.H.isin([0,10]).all() and val.lam.isin([0,25]).all()
    assert np.isfinite(val.CRPS).all()
    train = list(range(2,8 if k==7 else 5))
    reference = list(range(1,k+1))
    selected = min((classical(y,1,train,th).mean(),th) for th in THETA)[1]
    compare("classical theta positive",test.smap_theta,selected,0)
    compare("linear",test.linear,classical(y,0,reference,0.),1.e-7)
    compare("classical",test.SMAP,classical(y,0,reference,selected),1.e-7)
    with np.load(path/"forecast.npz") as archive:
        assert set(archive.files)=={f"{key}_{block}" for key in choices.index for block in ("p","mu","phi","m","short")}
        for key,row in choices.iterrows():
            if key=="SELECT":
                winner = min([(choices.loc[k,"val"],k) for k in ("B_ANCHOR","Z_ANCHOR")])[1]
                assert winner[0]==row.family
                compare("SELECT compared with B or Z",test.SELECT,test[winner],0)
            else:
                family,mode=key.split("_")
                best=restrictions(val[val.family==family],mode)
                compare("selected validation CRPS",row.val,best.CRPS,0.)
                compare("selected parameters",[row.E,row.tau,row.theta,row.H,row.lam],
                         [best.E,best.tau,best.theta,best.H,best.lam],0.)
            pfit,mfit,phi,kish,short=[archive[key+"_"+b] for b in ("p","mu","phi","m","short")]
            assert (phi>0).all() and (mfit>0).all() and (mfit<1).all()
            assert (pfit>=0).all() and (pfit<=1).all()
            assert row.short==short.sum()
            compare("median Kish",row.m,np.median(kish),1.e-10)
            compare("fitted forecast CRPS",test[key],beta_score(target,pfit,mfit,phi),1.e-7)
            N["validation and test status flags"] += int(not row.validopt)+int(not row.testopt)
    N["completed panel/library pairs"]+=1
    print(path.name, "OK", flush=True)


if __name__=="__main__":
    if SOURCE.exists():
        assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
    for panel in SAMPLE:
        for law in LAWS:
            arrays=generate(law,panel)
            for k in ([7] if law=="M" else [7,3]):
                verify(law,panel,k,arrays)
    for key in sorted(N):
        print(f"{key}: n={N[key]}",f"max_abs_error={MAX[key]:.12g}" if key in MAX else "")
    print("OK")

