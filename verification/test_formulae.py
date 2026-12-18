"""Independent checks on the executable formulae and the shared-parameter bound."""
from pathlib import Path
import csv
import shutil
import subprocess
import sys

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import betainc, ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.smaplocal import crps, censored, kernel, kish, Filter


def integrated(cdf,y):
    return (quad(lambda z: cdf(z)**2,0,y,epsabs=1e-13,epsrel=1e-12)[0]
            +quad(lambda z:(1-cdf(z))**2,y,1,epsabs=1e-13,epsrel=1e-12)[0])


@pytest.mark.parametrize("y",[0.,0.01,0.37,0.99,1.])
def test_closed_scores(y):
    for pi in (0.,.13,.85):
        for mu,phi in ((.1,4.),(.6,1.8),(.82,45.)):
            score=integrated(lambda z:pi+(1-pi)*betainc(mu*phi,(1-mu)*phi,z),y)
            assert float(crps(y,mu,phi,pi))==pytest.approx(score,abs=2e-12)
    for m,s in [(-.3,.4),(.4,.04),(1.05,.22)]:
        score=integrated(lambda z:ndtr((z-m)/s),y)
        assert float(censored(y,m,s))==pytest.approx(score,abs=2e-12)


def test_effective_size_and_log_slope():
    d=np.array([[0.,2.],[.4,1.6],[1.,1.]])
    age=np.array([[1.,0.],[3.,1.],[1.,3.]])
    for H in (0.,1.,10.):
        def value(t):
            return kish(kernel(d,age,t,H))
        for theta in (.01,.2,2.,7.):
            w=kernel(d,age,theta,H)
            p=w/w.sum(1,keepdims=True)
            q=w*w/(w*w).sum(1,keepdims=True)
            np.testing.assert_allclose(value(theta),1/(p*p).sum(1),rtol=1e-13)
            slope=2*((q-p)*2*d).sum(1)
            h=1.e-6
            fd=(np.log(value(theta+h))-np.log(value(theta-h)))/(2*h)
            np.testing.assert_allclose(fd,slope,atol=5e-10,rtol=2e-8)
    assert kish(kernel(d,age,.05,1.))[0]>kish(kernel(d,age,0.,1.))[0]


def test_crossing(tmp_path):
    (tmp_path/"tables").mkdir()
    script=tmp_path/"crossing_check.py"
    shutil.copyfile(ROOT/"exports/crossing_check.py",script)
    subprocess.run([sys.executable,str(script)],check=True)
    with (tmp_path/"tables/crossing.csv").open() as file:
        r=next(csv.DictReader(file))
    assert int(r["levels"])==19600
    assert [round(float(r[k]),5) for k in ("nominal","shifted")]==[-.48991,.08385]


def test_freezing_bound():
    """Compare a local recursion with the frozen column at identical coefficients."""
    rng=np.random.default_rng(18122026)
    for h in (1,3,7):
        for _ in range(30):
            y=rng.uniform(.01,.99,(3,42))
            past=np.zeros_like(y,dtype=bool)
            past[:,2:-h]=rng.random((3,40-h))>.18
            x=Filter(y,h,3,1,past,past,np.zeros(3),np.ones(3))
            z=x.mat
            b0,b=rng.normal(size=(2,4))
            d0,d=rng.uniform(-.9,.9,2)
            rg=x.residual(b0,d0)[0]
            rr=x.residual(b,d)[0]
            full=z@b+d*rr
            frozen=z@b+d*rg
            k=abs(d)
            B=np.linalg.norm(np.column_stack([z,rg]),axis=1).max()
            assert np.max(abs(full-frozen))<=k/(1-k)*B*np.linalg.norm(np.r_[b-b0,d-d0])+1e-12
            assert np.array_equal(x.residual(b0,d0)[0],rg)
