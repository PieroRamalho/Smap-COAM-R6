"""Estudo 2 - familias adicionais da verossimilhanca local ancorada.

  logistica  parte de presenca/ausencia da beta inflacionada de zeros (ZIB):
             P(y = 0 | x) = expit(a0 + x'a), log-verossimilhanca ponderada com ancora quadratica
             na informacao de Fisher (OPG) do ajuste global, como em smap_anchor.fit;
  zib        mistura pi * delta_0 + (1 - pi) * Beta(mu, phi): a parte beta e ajustada so nas
             observacoes positivas, com os mesmos pesos (que somam n_eff na vizinhanca toda) e
             ancora na beta global das positivas com informacao por observacao ZIB (N_pos/N);
  ln         logito-normal ancorada: minimos quadrados ponderados com penalidade
             (lambda/2) (c - c_g)' (Z'Z/N) (c - c_g) / sigma^2, solucao fechada.
"""
import math
import numpy as np
from scipy.special import expit
from scipy.stats import beta as beta_dist

from smap_anchor import TAUS


# ------------------------------------------------------------------ logistica ancorada
def _logit_terms(Z, dlt, a):
    eta = np.clip(Z @ a, -30.0, 30.0)
    p = expit(eta)
    ll = dlt * eta - np.logaddexp(0.0, eta)
    return eta, p, ll


def logistic_global(Z, dlt):
    """Ajuste global (pesos 1). Devolve (a_g, I_g) ou (None, None) se nao ha zeros (pi = 0)."""
    if dlt.sum() == 0:
        return None, None
    if dlt.sum() == len(dlt):
        return None, None
    a = np.zeros(Z.shape[1]); a[0] = math.log(dlt.mean() / (1 - dlt.mean()))
    a = logistic_fit(Z, dlt, np.ones(len(dlt)), a)
    _, p, _ = _logit_terms(Z, dlt, a)
    S = Z * (dlt - p)[:, None]
    Ig = S.T @ S / len(dlt) + 1e-8 * np.eye(Z.shape[1])
    return a, Ig


def logistic_fit(Z, dlt, w, a0, lam=0.0, ag=None, Ig=None, maxit=30):
    """max sum(w * ll) - lam/2 (a - ag)' Ig (a - ag), Newton com busca linear (objetivo concavo).
    w deve somar n_eff (pesos ja escalonados)."""
    a = a0.copy()
    def obj(a):
        _, p, ll = _logit_terms(Z, dlt, a)
        f = -np.sum(w * ll)
        if lam:
            da = a - ag; f += 0.5 * lam * da @ Ig @ da
        return f, p
    f, p = obj(a)
    for _ in range(maxit):
        g = -Z.T @ (w * (dlt - p))
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z
        if lam:
            g = g + lam * Ig @ (a - ag); H = H + lam * Ig
        H[np.diag_indices_from(H)] += 1e-10 * (1 + np.abs(np.diag(H)))
        try:
            st = -np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            break
        dec = -(g @ st)
        if not np.isfinite(dec) or dec <= 1e-12 * (1 + abs(f)):
            break
        t = 1.0
        while t > 1e-6:
            an = a + t * st
            fn, pn = obj(an)
            if np.isfinite(fn) and fn <= f - 1e-4 * t * dec:
                break
            t *= 0.5
        else:
            break
        a, f, p = an, fn, pn
    return a


# ------------------------------------------------------------------ ZIB
def zib_quantiles(pi, eta, rho, taus=TAUS):
    """Quantis da mistura pi*delta_0 + (1-pi)*Beta(mu, k): 0 se tau <= pi."""
    k = math.exp(rho); m = float(expit(eta))
    q = np.zeros(len(taus))
    if pi >= 1.0:
        return q
    j = taus > pi
    u = (taus[j] - pi) / (1.0 - pi)
    q[j] = beta_dist.ppf(np.clip(u, 1e-12, 1 - 1e-12), m * k, (1 - m) * k)
    return q


def zib_mean(pi, eta):
    return (1.0 - pi) * float(expit(eta))


# ------------------------------------------------------------------ logito-normal ancorada
class LNAnchor:
    """Prepara Z'Z/N e o ajuste global para a logito-normal ancorada."""
    def __init__(self, Z, z):
        self.Z, self.z = Z, z
        N = len(z)
        self.M = Z.T @ Z / N
        self.cg = np.linalg.lstsq(Z, z, rcond=None)[0]

    def fit(self, k, w, lam):
        """k: indices (ou mascara) da vizinhanca; w: pesos (qualquer escala) -> escalonados a n_eff."""
        Z, z = self.Z[k], self.z[k]
        wn = w / w.sum(); ne = 1.0 / np.sum(wn ** 2); we = wn * ne
        A = (Z * we[:, None]).T @ Z + lam * self.M
        b = Z.T @ (we * z) + lam * (self.M @ self.cg)
        A[np.diag_indices_from(A)] += 1e-10 * (1 + np.abs(np.diag(A)))
        c = np.linalg.solve(A, b)
        r = z - Z @ c
        s2 = np.sum(wn * r ** 2) * ne / max(ne - Z.shape[1], 1.0)
        return c, math.sqrt(max(s2, 1e-12)), ne


# ------------------------------------------------------------------ PIT a partir de quantis
def pit_q(Q, y, u):
    """PIT aproximado (K configuracoes x m niveis). Interpolacao linear da funcao quantil; se o
    observado coincide com uma massa pontual (quantis iguais, p.ex. zeros da ZIB), sorteia
    uniformemente no salto (u em (0,1) dado)."""
    K, m = Q.shape
    out = np.empty(K)
    for j in range(K):
        q = Q[j]
        lo = np.searchsorted(q, y, "left"); hi = np.searchsorted(q, y, "right")
        if hi > lo:                                       # empate: massa pontual em y
            Flo = 0.0 if lo == 0 else TAUS[lo - 1] + 0.5 / (m + 1)
            Fhi = TAUS[hi - 1] + 0.5 / (m + 1)
            Fhi = min(Fhi, 1.0)
            out[j] = Flo + u * (Fhi - Flo)
        else:
            out[j] = np.interp(y, q, TAUS, left=0.0, right=1.0)
    return out
