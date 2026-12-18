"""Conditional unit-interval ARMA fits. No source code from the reference repo runs here."""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import argparse
from datetime import datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import platform
import urllib.request

import numpy as np
import pandas as pd
import scipy
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import betainc, betaln, digamma, expit, logit, roots_legendre

D = Path(__file__).resolve().parent
ONS = "b5e2f287132a502c34574b2101e665ec348ea500be7d98e4cea5e1ef915356e8"
REF = "0bcade80f1a7cf960b7c839b92d67de71af44b82749cb7c6e40af417042054f9"
URL = ("https://raw.githubusercontent.com/tatianefribeiro/ubxiiarma/main/"
       "EAR_southeast_may01-2000_aug31-2019.csv")
if __package__:
    from .settings import CFG
else:
    import sys
    sys.path.insert(0, str(D.parent))
    from settings import CFG
FAMILIES = tuple(CFG.get('seasonal_families', ('UBXII', 'KARMA', 'BARMA')))
L2 = np.log(2.)
nodes, weights = roots_legendre(512)
nodes, weights = (nodes + 1.) / 2., weights / 2.


def read(historical=False, local=None):
    """Independent input check. The historical data are native monthly observations."""
    if historical:
        if local is None:
            with urllib.request.urlopen(URL, timeout=25) as response:
                data = response.read()
        else:
            data = Path(local).read_bytes()
        assert sha256(data).hexdigest() == REF
        table = pd.read_csv(BytesIO(data), float_precision="round_trip", encoding="utf-8-sig")
        assert table.Subsistema.eq("Sudeste/Centro-Oeste").all()
        dates = pd.DatetimeIndex(pd.to_datetime(table.iloc[:, 1], format="%d/%m/%Y"))
        assert dates.equals(pd.date_range("2000-05-01", "2019-08-01", freq="MS"))
        y = table.val_eaconsimp4.to_numpy() / 100.
    else:
        data = (D.parent / "ear.csv").read_bytes()
        assert sha256(data).hexdigest() == ONS
        table = pd.read_csv(BytesIO(data), parse_dates=["data"], float_precision="round_trip")
        dates = pd.DatetimeIndex(table.data)
        assert dates.equals(pd.date_range("2000-01-01", "2026-10-12"))
        assert table.ear.between(0., 100.).all()
        vals = pd.Series(table.ear.to_numpy() / 100., index=dates)
        valid = vals.resample("MS").count()
        complete = valid[valid == valid.index.days_in_month].index
        dates = pd.date_range("2000-01-01", "2026-09-01", freq="MS")
        assert dates.equals(complete)
        y = vals.resample("MS").mean().loc[dates].to_numpy()
    assert ((0 < y) & (y < 1)).all()
    phase = 2 * np.pi * np.arange(1, len(y) + 1) / 12.
    X = np.column_stack([np.cos(phase), np.sin(phase)])
    if historical:
        X = np.column_stack([X, (dates.year < 2002) | (dates.year >= 2013)])
    return dates, y, X


def log_link_term(t, family):
    """Log of A and derivative of log(A) w.r.t. t, including in the tail."""
    active = t >= -35
    v, dv = t.copy(), np.ones_like(t)
    u = t[active]
    if family == "KARMA":  # A = -log(1 - exp(t)), t < 0
        one_minus = -np.expm1(u)
        log_one_minus = np.where(u < -.69, np.log1p(-np.exp(u)), np.log(one_minus))
        v[active] = np.log(-log_one_minus)
        dv[active] = np.exp(u - log_one_minus - v[active])
    else:                    # A = log(1 + exp(t))
        v[active] = np.log(np.logaddexp(0., u))
        dv[active] = expit(u) * np.exp(-v[active])
    return v, dv


def contributions(y, eta, k, family):
    """Log likelihood, score w.r.t. eta, score w.r.t. log(k)."""
    ly = np.log(y)
    if family == "BARMA":
        a, b = k * expit(eta), k * expit(-eta)
        lm = np.log1p(-y)
        da, db = ly - digamma(a) + digamma(k), lm - digamma(b) + digamma(k)
        ll = (a-1)*ly + (b-1)*lm - betaln(a, b)
        return ll, a*b/k*(da-db), a*da+b*db
    lm = -np.logaddexp(0., -eta)
    if family == "KARMA":
        ty, tm = k*ly, k*lm
        dt = k*expit(-eta)
    else:
        ty, tm = k*np.log(-ly), k*np.log(-lm)
        dt = k*expit(-eta)/lm
    logAy, dy = log_link_term(ty, family)
    logAm, dm = log_link_term(tm, family)
    # delta = log(2) / A(median), C = delta A(y)
    ratio = L2*np.exp(logAy - logAm)
    common = np.log(k) + np.log(L2) - logAm - ly - ratio
    de = (ratio-1)*dm*dt
    dk = 1 + (ratio-1)*dm*tm - ratio*dy*ty
    if family == "KARMA":
        ll = common + ty + np.exp(logAy)
        dk += ty*(1+np.exp(logAy)*dy)
    else:
        ll = common + (k-1)*np.log(-ly) - np.exp(logAy)
        dk += ty*(1-expit(ty))
    return ll, de, dk


def state(p, X, z, ma):
    """The target is excluded from its predictor. lfilter solves the error recursion."""
    a, b = p[1:3]
    v = X @ p[3:3+X.shape[1]]
    m = p[-2] if ma else 0.
    base = p[0] + v[2:] + a*(z[1:-1]-v[1:-1]) + b*(z[:-2]-v[:-2])
    lagged = np.r_[0., lfilter([1.], [1., m], z[2:-1]-base[:-1])]
    return base + m*lagged, lagged, v


def objective(p, X, y, z, ma, family):
    eta, prev, v = state(p, X, z, ma)
    # Exclude floating-point overflow in trial steps only.
    if np.max(np.abs(eta)) > 65.:
        return 1e60, np.zeros_like(p)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        ll, de, dk = contributions(y[2:], eta, np.exp(p[-1]), family)
    if not np.all(np.isfinite([ll, de, dk])):
        return 1e60, np.zeros_like(p)
    # Apply the transpose of the causal filter to the per-time scores.
    m = p[-2] if ma else 0.
    adj = lfilter([1.], [1., m], de[::-1])[::-1]
    dx = X[2:] - p[1]*X[1:-1] - p[2]*X[:-2]
    grad = np.r_[adj.sum(), adj@(z[1:-1]-v[1:-1]), adj@(z[:-2]-v[:-2]), adj@dx]
    if ma:
        grad = np.r_[grad, adj@prev]
    return -ll.mean(), -np.r_[grad, dk.sum()]/len(eta)


def fit(X, y, ma, family):
    z = logit(y)
    Z = np.column_stack([np.ones(len(y)-2), z[1:-1], z[:-2], X[2:]])
    start = np.linalg.lstsq(Z, z[2:], rcond=None)[0]
    dx = X[2:] - start[1]*X[1:-1] - start[2]*X[:-2]
    start[3:] = np.linalg.lstsq(dx, X[2:]@start[3:], rcond=None)[0]
    scale = {"UBXII": 4., "KARMA": 8., "BARMA": 60.}[family]
    bounds = [(-8., 8.), (-3., 3.), (-3., 3.)] + [(-8., 8.)]*X.shape[1]
    if ma:
        bounds.append((-.995, .995))
    bounds.append((np.log(.02), np.log(100000. if family == "BARMA" else 60.)))
    args = (X, y, z, ma, family)
    trials = []
    for m, factor in [(0., 1.), (-.45, .6), (.45, 1.5)]:
        x0 = np.r_[start, m, np.log(scale*factor)] if ma else np.r_[start, np.log(scale*factor)]
        # A scaled, bounded step avoids poor line searches from dispersed starts.
        scaled = np.r_[np.full(len(x0)-1, .05), .4]
        def loss(t):
            v, g = objective(t*scaled, *args)
            return v, g*scaled
        res = minimize(loss, x0/scaled, jac=True, method="L-BFGS-B",
                       bounds=np.asarray(bounds)/scaled[:, None],
                       options=dict(ftol=2e-14, gtol=1e-9, maxiter=1000, maxls=60))
        p = res.x*scaled
        grad = objective(p, *args)[1]
        on_bound = np.any(np.abs(np.asarray(bounds)-p[:, None]) < 1e-5)
        trials.append((res.fun, p, res.success, np.max(np.abs(grad)), bool(on_bound)))
    best, p, ok, norm, boundary = min(trials, key=lambda r: r[0])
    assert ok and norm < 1e-4 and not boundary, (family, ma, trials)
    # Verify the gradient at a nearby point with a central difference.
    w = p + np.linspace(-.012, .012, len(p))
    eps = 1e-6
    numeric = np.asarray([(objective(w+d,*args)[0]-objective(w-d,*args)[0])/(2*eps)
                          for d in eps*np.eye(len(p))])
    err = np.max(np.abs(numeric - objective(w,*args)[1]))
    assert err < 3e-6, (family, ma, err)
    info = dict(family=family, q=int(ma), n_train=len(y), n_likelihood=len(y)-2,
                intercept=p[0], phi1=p[1], phi2=p[2], cosine=p[3], sine=p[4],
                crisis=p[5] if X.shape[1]==3 else 0., theta=p[-2] if ma else 0.,
                shape=np.exp(p[-1]), nll=best*(len(y)-2), grad_max=norm, boundary=boundary,
                gradient_check=err, starts_ok=sum(t[2] for t in trials),
                starts_same=sum(abs(t[0]-best)<1e-7 for t in trials),
                worst_start_gap=(max(t[0] for t in trials)-best)*(len(y)-2))
    return p, info


def cdf(x, mu, k, family):
    if family == "BARMA":
        return betainc(k*mu,k*(1-mu),x)
    if family == "KARMA":
        return -np.expm1(-L2 * np.log1p(-np.power(x,k)) / np.log1p(-(mu**k)))
    return np.exp(-L2 * np.log1p(np.power(-np.log(x),k)) / np.log1p((-np.log(mu))**k))


def crps(y, mu, k, family):
    """Return integral CRPS and diagnostics against independent quadrature."""
    def F(x):
        return cdf(x, mu, k, family)
    if family == "BARMA":
        a, b = k*mu, k*(1-mu)
        half_gini = 2/k*np.exp(betaln(2*a,2*b)-2*betaln(a,b))
        score = y*(2*F(y)-1)+mu*(1-2*betainc(a+1,b,y))-half_gini
    else:
        opt = dict(epsabs=3e-12, epsrel=3e-12, limit=150)
        score = quad(lambda t:F(t)**2, 0., y, **opt)[0]
        score += quad(lambda t:(1-F(t))**2, y, 1., **opt)[0]
        assert abs(F(mu) - .5) < 1.e-11
    check = y*(weights @ F(y*nodes)**2) + (1-y)*(weights @ (1-F(y+(1-y)*nodes))**2)
    assert abs(score-check) < 1e-7 and 0 <= score <= 1, (y, mu, k, score, check)
    return score, abs(score-check)


def evaluate():
    dates, y, X = read()
    n = dates.get_loc(CFG.get('test_start','2019-01-01'))
    months = dates[n:].strftime('%Y-%m')
    predictions, fits, summary = [], [], []
    for ma in map(bool, CFG.get('seasonal_ma_orders',[1,0])):
        scores = dict(month=months, y=y[n:])
        for family in FAMILIES:
            p, info = fit(X[:n], y[:n], ma, family)
            k = info['shape']
            fits.append(info)
            mu = expit(state(p, X, logit(y), ma)[0][n-2:])
            # Invariance to truncating the data at each forecast origin.
            vals = []
            for i, m in enumerate(mu, n):
                prefix = np.r_[logit(y[:i]), 0.]
                assert abs(m-expit(state(p,X[:i+1],prefix,ma)[0][-1])) < 1e-12
                c, error = crps(y[i], m, k, family)
                vals.append(c)
                predictions.append(dict(month=months[i-n], y=y[i], family=family,
                                        q=int(ma), mu=m, shape=k, crps=c, check_abs=error))
            scores[family] = vals
            summary.append(dict(family=family, q=int(ma), mean_crps=np.mean(vals),
                                n=len(vals), first=months[0], last=months[-1]))
        pd.DataFrame(scores).to_csv(D / ('monthly.csv' if ma else 'ar.csv'),index=False)
    pd.DataFrame(predictions).to_csv(D/'forecasts.csv',index=False)
    pd.DataFrame(fits).to_csv(D/'parameters.csv',index=False)
    frame = pd.DataFrame(summary)
    frame.to_csv(D/'means.csv', index=False)
    print(frame.to_string(index=False))
    print('max quadrature delta',max(row['check_abs'] for row in predictions))


def historical(local):
    dates, y, X = read(historical=True, local=local)
    n = dates.get_loc('2018-11-01')
    pred, fits = [], []
    for family in FAMILIES:
        p, info = fit(X[:n],y[:n],False,family)
        fits.append(info)
        z = np.empty(len(y))
        z[:n] = logit(y[:n])
        for i in range(n,len(y)):
            z[i] = p[0] + X[i]@p[3:6] + p[1:3]@(z[i-2:i][::-1]-X[i-2:i][::-1]@p[3:6])
            error = expit(z[n:i+1]) - y[n:i+1]
            pred.append(dict(family=family, month=dates[i].strftime('%Y-%m'), h=i-n+1,
                             y=y[i], point=expit(z[i]), mse=np.mean(error**2),
                             mape_pct=np.mean(abs(error/y[n:i+1]))*100))
    pd.DataFrame(fits).to_csv(D/'reference_parameters.csv',index=False)
    frame = pd.DataFrame(pred)
    frame.to_csv(D/'reference.csv', index=False)
    print(frame[frame.h==len(y)-n].to_string(index=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--historical', action='store_true')
    parser.add_argument('--csv', help='Optional local copy of the original 232-month CSV')
    args = parser.parse_args()
    if args.historical:
        historical(args.csv)
    else:
        evaluate()
    log = [datetime.now().astimezone().isoformat(), 'Python '+platform.python_version(),
           'NumPy '+np.__version__, 'SciPy '+scipy.__version__, 'pandas '+pd.__version__,
           'input '+(REF if args.historical else ONS)]
    for path in (D/'protocolo.md',Path(__file__)):
        log.append(path.name+' '+sha256(path.read_bytes()).hexdigest())
    (D/('reference_log.txt' if args.historical else 'log.txt')).write_text(
        '\n'.join(log)+'\n',encoding='utf8')


if __name__ == '__main__':
    main()

