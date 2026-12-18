"""Parametrically anchored local-likelihood S-map for unit-interval time series (v2).

For a query state x_s, the local model is
    y_{i+T} | x_i ~ D(mu_i, kappa),   logit(mu_i) = o_{i+T} + z_i' c,
with D in {beta (mean), Kumaraswamy (median), unit Burr XII (median)}, and the local
estimate maximizes the penalized weighted log-likelihood
    sum_i w~_i log f(y_{i+T}; mu_i, kappa) - (lambda/2) (v - v_g)' I_g (v - v_g),
where v = (c, log kappa), v_g is the global (theta = 0) maximum-likelihood fit of the
same family -- a direct T-step betaAR / KAR / UBXII-AR model with the same regressors --
I_g is its average per-observation Fisher information (outer product of scores), and
the S-map weights w_i = exp(-2 theta d_i / dbar) are rescaled to sum to the Kish
effective sample size n_eff = (sum w)^2 / sum w^2.  The penalty is a unit-information
prior (Kass & Wasserman, 1995) centred at the parametric fit and worth lambda
observations: lambda = 0 gives the local-likelihood S-map, lambda -> infinity (or
theta = 0) the global parametric model.  Because n_eff shrinks as theta grows, the
anchor automatically matters more when the neighbourhood is small.
"""
import numpy as np
from scipy.special import digamma, gammaln, expit
from scipy.spatial.distance import cdist
from scipy.optimize import minimize
from scipy.stats import beta as beta_dist

TRUNC = 1e-12
TAUS = np.arange(1, 40) / 40.0          # 0.025, ..., 0.975
LTAU = np.log(2.0)                      # -log(0.5): median parametrization
LOGK_BOUNDS = {"beta": (np.log(0.5), np.log(1e6)),
               "kw": (np.log(0.05), np.log(1e3)),
               "ubxii": (np.log(0.05), np.log(1e4))}


def embed(z, E, rows):
    return np.column_stack([z[rows - k] for k in range(E)])


def design(Xl, Xp):
    mu, sd = Xl.mean(0), Xl.std(0) + 1e-12
    return np.c_[np.ones(len(Xl)), (Xl - mu) / sd], np.c_[np.ones(len(Xp)), (Xp - mu) / sd]


def _log1mexp(x):
    """log(1 - exp(x)) for x < 0, stable."""
    x = np.minimum(x, -1e-300)
    return np.where(x > -0.693, np.log(-np.expm1(x)), np.log1p(-np.exp(x)))


def _softplus_log(x):
    out = np.empty_like(x)
    neg = x < -30
    out[neg] = x[neg]
    out[~neg] = np.log(np.logaddexp(0.0, x[~neg]))
    return out


# ------------------------------------------------------------------ per-observation terms
def terms(fam, eta, y, ly, l1y, lu, rho):
    """Log-density (full), d/d eta and d/d rho (rho = log shape), vectors."""
    k = np.exp(rho)
    if fam == "beta":
        m = expit(eta); a, b = m * k, (1 - m) * k
        ys = ly - l1y
        ms = digamma(a) - digamma(b)
        ll = gammaln(k) - gammaln(a) - gammaln(b) + (a - 1) * ly + (b - 1) * l1y
        deta = k * (ys - ms) * m * (1 - m)
        drho = k * (m * (ys - ms) + l1y - digamma(b) + digamma(k))
        return ll, deta, drho
    if fam == "kw":
        lm = -np.logaddexp(0.0, -eta)                  # log mu
        A = _log1mexp(k * lm)                          # log(1 - mu^k) < 0
        L = np.log(0.5)
        bb = L / A                                     # b > 0
        Bv = _log1mexp(k * ly)                         # log(1 - y^k)
        ll = np.log(k) + np.log(bb) + (k - 1) * ly + (bb - 1) * Bv
        dl_db = 1 / bb + Bv
        r_m = 1.0 / np.expm1(-k * lm)                  # mu^k / (1 - mu^k)
        r_y = 1.0 / np.expm1(-k * ly)                  # y^k / (1 - y^k)
        mu = np.exp(lm)
        dA_deta = -k * r_m * (1 - mu)
        deta = dl_db * (-bb / A) * dA_deta
        dA_dk = -r_m * lm
        dk = 1 / k + ly + (bb - 1) * (-r_y * ly) + dl_db * (-bb / A) * dA_dk
        return ll, deta, k * dk
    # unit Burr XII, median parametrization (Ribeiro et al., 2024), log-space
    q = np.clip(expit(eta), 1e-15, 1 - 1e-15)
    s = -np.log(q); ls = np.log(s)
    xs, xu = k * ls, k * lu
    logA = _softplus_log(xs)
    B = np.logaddexp(0.0, xu)
    BoA = np.exp(np.minimum(np.log(np.maximum(B, 1e-300)) - logA, 600.0))
    ll = np.log(LTAU) - logA + np.log(k) + (k - 1) * lu - LTAU * BoA - B - ly
    g = -1 + LTAU * BoA
    rs = np.ones_like(xs); kk = xs >= -30
    rs[kk] = np.exp(-np.logaddexp(0.0, -xs[kk]) - np.log(np.logaddexp(0.0, xs[kk])))
    deta = g * k * rs * (-(1 - q) / s)
    eu = expit(xu)
    log_eu_over_A = -np.logaddexp(0.0, -xu) - logA
    dk = g * ls * rs + 1 / k + lu - (LTAU * np.exp(np.minimum(log_eu_over_A, 600.0)) + eu) * lu
    return ll, deta, k * dk


class Data:
    """Response transforms precomputed once."""
    def __init__(self, y):
        self.y = y; self.ly = np.log(y); self.l1y = np.log1p(-y); self.lu = np.log(-np.log(y))

    def sub(self, k):
        d = Data.__new__(Data)
        d.y, d.ly, d.l1y, d.lu = self.y[k], self.ly[k], self.l1y[k], self.lu[k]
        return d


def _obj(par, fam, Z, d, off, w, lam, vg, Ig):
    c, rho = par[:-1], par[-1]
    ll, deta, drho = terms(fam, off + Z @ c, d.y, d.ly, d.l1y, d.lu, rho)
    f = -np.sum(w * ll)
    g = -np.r_[Z.T @ (w * deta), np.sum(w * drho)]
    if lam:
        dv = par - vg
        Igdv = Ig @ dv
        f += 0.5 * lam * dv @ Igdv
        g = g + lam * Igdv
    if not np.isfinite(f):
        return 1e300, np.zeros_like(par)
    return f, g


def _eval(par, fam, Z, d, off, wn, lamn, vg, Ig, hess=False):
    """Objective (to minimize), gradient and Hessian. The Hessian is exact up to forward
    differences of the analytic per-observation scores in the two scalar arguments (eta, rho),
    so it costs two extra evaluations of `terms`; if it is not positive definite the BHHH
    (outer-product) matrix is used instead."""
    c, rho = par[:-1], par[-1]
    eta = off + Z @ c
    ll, deta, drho = terms(fam, eta, d.y, d.ly, d.l1y, d.lu, rho)
    f = -np.sum(wn * ll)
    g = -np.append(Z.T @ (wn * deta), np.dot(wn, drho))
    if lamn:
        dv = par - vg
        Igdv = Ig @ dv
        f += 0.5 * lamn * dv @ Igdv
        g = g + lamn * Igdv
    if not hess:
        return f, g, None
    eps = 1e-6
    _, de1, dr1 = terms(fam, eta + eps, d.y, d.ly, d.l1y, d.lu, rho)
    _, de2, dr2 = terms(fam, eta, d.y, d.ly, d.l1y, d.lu, rho + eps)
    hee = (de1 - deta) / eps; her = 0.5 * ((de2 - deta) + (dr1 - drho)) / eps; hrr = (dr2 - drho) / eps
    P = len(par)
    H = np.empty((P, P))
    H[:-1, :-1] = -(Z * (wn * hee)[:, None]).T @ Z
    H[:-1, -1] = H[-1, :-1] = -Z.T @ (wn * her)
    H[-1, -1] = -np.sum(wn * hrr)
    if lamn:
        H = H + lamn * Ig
    ok = np.all(np.isfinite(H))
    if ok:                                       # make positive definite with the smallest ridge
        tau = 0.0
        for _ in range(12):
            try:
                np.linalg.cholesky(H if tau == 0.0 else H + tau * np.eye(P))
                break
            except np.linalg.LinAlgError:
                tau = max(1e-10 * np.abs(np.diag(H)).max(), 10 * tau)
        else:
            ok = False
        if tau > 0.0:
            H = H + tau * np.eye(P)
    if not ok:                                   # BHHH fallback (always positive semidefinite)
        Sm = np.column_stack([Z * deta[:, None], drho])
        H = (Sm * wn[:, None]).T @ Sm
        if lamn:
            H = H + lamn * Ig
        H[np.diag_indices(P)] += 1e-10 * (1 + np.abs(np.diag(H)))
    return f, g, H


def fit(fam, Z, d, off, w, v0, lam=0.0, vg=None, Ig=None, maxit=50, method="newton"):
    """Maximize sum(w * loglik) - lam/2 * dv' Ig dv by Newton steps with a backtracking
    (Armijo) line search. The objective is divided by sum(w), which leaves the maximizer
    unchanged. Falls back to L-BFGS-B if the Newton iteration fails."""
    lo, hi = LOGK_BOUNDS[fam]
    sw = w.sum(); wn = w / sw; lamn = lam / sw
    v = v0.copy(); v[-1] = np.clip(v[-1], lo, hi)
    if method == "lbfgs":
        return _fit_lbfgs(fam, Z, d, off, wn, v, lamn, vg, Ig)
    f, g, H = _eval(v, fam, Z, d, off, wn, lamn, vg, Ig, hess=True)
    if not np.isfinite(f):
        return _fit_lbfgs(fam, Z, d, off, wn, v, lamn, vg, Ig)
    for _ in range(maxit):
        try:
            step = -np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return _fit_lbfgs(fam, Z, d, off, wn, v, lamn, vg, Ig)
        dec = -(g @ step)
        if not np.isfinite(dec) or dec < 0:
            return _fit_lbfgs(fam, Z, d, off, wn, v, lamn, vg, Ig)
        if dec <= 1e-13 * (1 + abs(f)):
            break
        tstep, ok = 1.0, False
        while tstep > 1e-6:
            vn = v + tstep * step
            vn[-1] = np.clip(vn[-1], lo, hi)
            fn = _eval(vn, fam, Z, d, off, wn, lamn, vg, Ig)[0]
            if np.isfinite(fn) and fn <= f - 1e-4 * tstep * dec:
                ok = True
                break
            tstep *= 0.5
        if not ok:
            break
        df = f - fn
        v = vn
        f, g, H = _eval(v, fam, Z, d, off, wn, lamn, vg, Ig, hess=True)
        if df < 1e-13 * (1 + abs(f)) and tstep == 1.0:
            break
    return v


def _fit_lbfgs(fam, Z, d, off, wn, v0, lamn, vg, Ig):
    bounds = [(None, None)] * (len(v0) - 1) + [LOGK_BOUNDS[fam]]
    r = minimize(_obj, v0, args=(fam, Z, d, off, wn, lamn, vg, Ig), jac=True, method="L-BFGS-B",
                 bounds=bounds, options=dict(maxiter=1000))
    return r.x


def global_fit(fam, Z, d, off):
    """Global ML fit (weights 1/N scaled to N): start from least squares on the logit scale."""
    zl = np.log(d.y / (1 - d.y)) - off
    c0 = np.linalg.lstsq(Z, zl, rcond=None)[0]
    w = np.ones(len(d.y))
    best = None
    for k0 in ({"beta": [50.0, 500.0], "kw": [1.0, 5.0], "ubxii": [2.0, 10.0]}[fam]):
        v = fit(fam, Z, d, off, w, np.r_[c0, np.log(k0)])
        f = _obj(v, fam, Z, d, off, w, 0, None, None)[0]
        if best is None or f < best[0]:
            best = (f, v)
    v = best[1]
    ll, deta, drho = terms(fam, off + Z @ v[:-1], d.y, d.ly, d.l1y, d.lu, v[-1])
    S = np.c_[Z * deta[:, None], drho]
    Ig = S.T @ S / len(S) + 1e-10 * np.eye(S.shape[1])   # outer-product (OPG) information per obs
    return v, Ig


def quantiles(fam, eta, rho, taus=TAUS):
    k = np.exp(rho)
    m = expit(eta)
    if fam == "beta":
        return beta_dist.ppf(taus, m * k, (1 - m) * k)
    if fam == "kw":
        A = _log1mexp(k * np.log(m))
        bb = np.log(0.5) / A
        return np.exp(_log1mexp(np.log1p(-taus) / bb) / k)
    # ubxii
    ls = np.log(-np.log(m))
    logA = _softplus_log(np.atleast_1d(k * ls))[0]
    x = -np.log(taus) * np.exp(logA) / LTAU
    lt = np.where(x > 1e-12, np.log(np.expm1(np.maximum(x, 1e-300))), np.log(-np.log(taus)) + logA - np.log(LTAU))
    return np.exp(-np.exp(lt / k))


def point(fam, eta, rho):
    """Point forecast: conditional mean (beta) or median (Kumaraswamy, UBXII)."""
    return expit(eta)


def anchored_grid(Xl, yl, offl, Xp, offp, fam, thetas, lams, excl=None, taus=TAUS, return_neff=False,
                  center="global"):
    """Forecasts for every (theta, lambda) on the grid, sharing distances, weights and warm
    starts. Key (0, 0) is the global parametric fit. excl = (pred_times, lib_times, radius)
    removes temporal neighbours (and refits the anchor without them) for cross-validation.
    Returns dict key -> (points (M,), quantiles (M, len(taus)))."""
    Zl, Zp = design(Xl, Xp)
    d = Data(yl)
    M = len(Zp)
    lams_desc = sorted(lams, reverse=True)
    out = {(0.0, 0.0): (np.empty(M), np.empty((M, len(taus))))}
    for th in thetas:
        for lam in lams:
            out[(th, lam)] = (np.empty(M), np.empty((M, len(taus))))
    neff = {th: np.empty(M) for th in thetas}
    D = cdist(Xp, Xl)
    if excl is None:
        vg, Ig = global_fit(fam, Zl, d, offl)
        Dm = D
    else:
        tp, tl, rad = excl
        mask = np.abs(tp[:, None] - tl[None, :]) <= rad
        Dm = np.where(mask, np.nan, D)
    dbar = np.nanmean(Dm, axis=1)
    for i in range(M):
        if excl is not None:
            keep = ~mask[i]
            vg, Ig = global_fit(fam, Zl[keep], d.sub(keep), offl[keep])
        eta_g = offp[i] + Zp[i] @ vg[:-1]
        out[(0.0, 0.0)][0][i] = point(fam, eta_g, vg[-1])
        out[(0.0, 0.0)][1][i] = quantiles(fam, eta_g, vg[-1], taus)
        for th in thetas:
            w = np.exp(-2.0 * th * Dm[i] / dbar[i])
            if excl is not None:
                w = np.where(mask[i], 0.0, w)
            k = w > TRUNC * np.nanmax(w)
            w = w[k]; wn = w / w.sum(); ne = 1.0 / np.sum(wn ** 2); we = wn * ne
            neff[th][i] = ne
            Zk, dk, ok = Zl[k], d.sub(k), offl[k]
            # centre of the penalty: the global fit, or (ablation) the global intercept and
            # shape with all slopes set to zero, as in ridge-type regularized S-maps
            vc = vg if center == "global" else np.r_[vg[0], np.zeros(len(vg) - 2), vg[-1]]
            v = vc.copy()
            for lam in lams_desc:
                v = fit(fam, Zk, dk, ok, we, v, lam, vc, Ig)
                eta = offp[i] + Zp[i] @ v[:-1]
                out[(th, lam)][0][i] = point(fam, eta, v[-1])
                out[(th, lam)][1][i] = quantiles(fam, eta, v[-1], taus)
    if return_neff:
        return out, neff
    return out


def crps_q(Q, y, taus=TAUS):
    """CRPS approximated by twice the mean quantile (pinball) loss over the levels taus."""
    u = y[:, None] - Q
    return 2 * np.mean(np.maximum(taus * u, (taus - 1) * u), axis=1)


# ------------------------------------------------------------------ combination and tools
def stack_lp(Qs, y, taus=TAUS, ridx=None):
    """CRPS stacking of quantile forecasts (quantile averaging / Vincentization).
    Qs: (K, n, m) candidate quantiles, y: (n,). Returns weights w >= 0, sum(w) = 1, that
    minimize the mean pinball loss of sum_k w_k Q_k over all n forecasts and m levels,
    i.e. the quantile-based CRPS of the combined forecast -- a linear program (HiGHS)."""
    from scipy.optimize import linprog
    from scipy import sparse
    K, n, m = Qs.shape
    nm = n * m
    A = Qs.reshape(K, nm).T                                   # (nm, K)
    tt = np.tile(taus, n)
    c = np.r_[np.zeros(K), tt, 1 - tt] / nm
    I = sparse.identity(nm, format="csr")
    Aeq = sparse.vstack([sparse.hstack([sparse.csr_matrix(A), I, -I]),
                         sparse.hstack([sparse.csr_matrix(np.ones((1, K))), sparse.csr_matrix((1, 2 * nm))])])
    beq = np.r_[np.repeat(y, m), 1.0]
    r = linprog(c, A_eq=Aeq.tocsr(), b_eq=beq, bounds=(0, None), method="highs")
    w = np.clip(r.x[:K], 0, None)
    return w / w.sum()


def combine(Qs, w):
    """Quantile average sum_k w_k Q_k (monotone in tau because every Q_k is). Members with
    zero weight are skipped, so a failed (NaN) fit that received no weight does not propagate."""
    w = np.asarray(w, float); k = w > 0
    return np.tensordot(w[k], np.asarray(Qs)[k], axes=1)


def pit_from_q(Q, y, taus=TAUS):
    """Approximate PIT values by linear interpolation of the quantile function."""
    out = np.empty(len(y))
    for i in range(len(y)):
        q = np.maximum.accumulate(Q[i])
        out[i] = np.interp(y[i], q, taus, left=0.0, right=1.0)
    return out


def rvs(fam, eta, rho, u):
    """Draws by inversion: the quantile function at uniform u (scalar eta, vector u)."""
    return quantiles(fam, eta, rho, np.atleast_1d(u))
