"""Small checks of the score functions against CDF quadrature."""
import unittest
import numpy as np
from scipy.special import betainc,logit,ndtr
from scipy.integrate import quad
import scores


def cdf_score(y,f,pts=()):
    breaks = sorted({0.,1.,y,*[t for t in pts if 0<t<1]})
    return sum(quad(lambda u:(f(u)-float(u>=y))**2, l,r,epsabs=1e-13,
                    epsrel=1e-12,limit=200)[0] for l,r in zip(breaks,breaks[1:]))


class Check(unittest.TestCase):
    def test_mixture(self):
        for y in [0.,.001,.3,1.]:
            for a,b,p in [(.55,8.,.1),(1.,1.,0.),(80.,3.,.55),(1.3,.75,1.)]:
                exact = cdf_score(y,lambda x:p+(1-p)*betainc(a,b,x))
                self.assertAlmostEqual(scores.beta(y,np.log(a/b),np.log(a+b),p),exact,places=11)
    def test_censored(self):
        for y in [0.,.12,1.]:
            for m,s in [(.1,.001),(.7,.3),(-5.,2.),(1.25,.25)]:
                exact = cdf_score(y,lambda x:ndtr((x-m)/s),[m,m-8*s,m+8*s])
                self.assertAlmostEqual(scores.censored(y,m,s),exact,places=11)
    def test_logit(self):
        for y in [0.,.01,.5,1.]:
            for m,s in [(-3.,.5),(1.,1.),(0.,5.),(-8.,11.),(5.,20.)]:
                exact = cdf_score(y,lambda x:ndtr((logit(x)-m)/s))
                self.assertAlmostEqual(scores.logit_normal(y,m,s)[0],exact,places=9)
    def test_empirical(self):
        for n in (2,11,400):
            x = np.random.default_rng(18122026).uniform(size=(3,n))
            y = np.array([0.,.25,1.])
            diff = np.abs(x[:,:,None]-x[:,None,:]).sum(axis=(1,2))/2
            for iid in [False,True]:
                direct = np.abs(y[:,None]-x).mean(1)-diff/n/(n-int(iid))
                np.testing.assert_allclose(scores.empirical(y,x,iid=iid),direct,atol=1e-12)


if __name__=="__main__":
    unittest.main()

