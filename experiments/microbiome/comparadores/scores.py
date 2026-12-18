"""CRPS on [0,1]. Responses are always scored on their original measured scale."""
import numpy as np
from scipy.special import betainc, betaln, expit, ndtr, logit, roots_legendre

SQRT_PI = np.sqrt(np.pi)
INV_RT2PI = 1/np.sqrt(2*np.pi)
RULE = roots_legendre(32)


def beta(y, eta, rho, p=0.):
    """Beta or zero-inflated beta. Use both signs of eta to avoid cancellation."""
    k = np.exp(rho)
    m = expit(eta)
    a, b = k*m, k*expit(-eta)
    # If one shape underflows, take the corresponding limiting point mass.
    edge = (a == 0) | (b == 0)
    a, b = np.where(edge, 1., a), np.where(edge, 1., b)
    absolute = m-y+2*(y*betainc(a,b,y)-m*betainc(a+1,b,y))
    gini = 2*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/k
    absolute, gini = np.where(edge, np.abs(m-y), absolute), np.where(edge,0.,gini)
    return p*y + (1-p)*absolute - p*(1-p)*m - (1-p)**2*gini


def censored(y, m, s):
    """Normal clipped to [0,1], including both endpoint atoms."""
    def h(t):
        a = ndtr(t)
        return t*a*a + 2*a*INV_RT2PI*np.exp(-t*t/2)-ndtr(np.sqrt(2)*t)/SQRT_PI
    s = np.asarray(s)
    sd = np.where(s>0,s,1.)
    z = (y-m)/sd
    ans = sd*(h(z)-h(-m/sd)+h(-z)-h((m-1)/sd))
    # Avoid catastrophic cancellation for extreme locations.
    return np.where(s==0,abs(np.clip(m,0.,1.)-y),
                    np.where(m < -12*s,y,np.where(m>1+12*s,1-y,ans)))


def logit_normal(y, m, s, rule=RULE):
    """Integrate twice the quantile loss on the standard normal scale.

    Split at the observation and at the logistic transition. Tails dropped
    beyond ten standard deviations contribute less than 4e-23 to CRPS.
    """
    y,m,s = [np.ravel(a) for a in np.broadcast_arrays(y,m,s)]
    z = np.where(s>0,s,1.)
    cut = np.clip((logit(y)-m)/z,-10.,10.)
    pieces = np.clip((np.array([-24.,-8.,0.,8.,24.])-m[:,None])/z[:,None], -10.,10.)
    knots = np.sort(np.column_stack((np.full_like(cut,-10.),pieces,cut,
                                     np.full_like(cut,-4.),np.zeros_like(cut),
                                     np.full_like(cut,4.),np.full_like(cut,10.))),axis=1)
    rows, cols = np.nonzero(np.diff(knots)>0)
    lo,hi = knots[rows,cols],knots[rows,cols+1]
    x,w = rule
    a = ((hi+lo)[:,None]+(hi-lo)[:,None]*x)/2
    pred = expit(m[rows,None]+s[rows,None]*a)
    d = np.abs(pred-y[rows,None])
    q = ndtr(np.where(a<=cut[rows,None],a,-a))
    loss = (hi-lo)*INV_RT2PI*((d*q*np.exp(-a*a/2))@w)
    ans = np.bincount(rows,weights=loss,minlength=len(y))
    return np.where(s==0,abs(expit(m)-y),ans)


def empirical(y, draws, *, iid=False):
    """Exact empirical score or unbiased MC U-statistic for iid draws."""
    draws = np.sort(draws,axis=-1)
    n = draws.shape[-1]
    if n <= int(iid):
        raise ValueError("Insufficient samples")
    gini = (draws@(2*np.arange(n)+1-n))/(n*(n-int(iid)))
    return np.abs(draws-np.expand_dims(y,-1)).mean(axis=-1)-gini

