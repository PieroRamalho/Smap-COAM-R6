"""GP-EDM (Munch, Poynor & Arriaza 2017, Ecological Complexity 32:134-143) para comparacao.

Modelo: a_{t+h} = f(x_t) + e,  f ~ GP(0, tau^2 prod_l exp(-(phi_l (x_l - x'_l))^2)),
e ~ N(0, sigma^2), entradas escalonadas pela amplitude na biblioteca (C_l = max - min), como no
artigo original. Prioris: phi_l ~ meia-normal (escala s), sigma^2/Var(a) e tau^2/Var(a) ~
Beta(1.1, 1.1). Hiperparametros no MAP (L-BFGS sobre log phi e logit das fracoes de variancia;
o objetivo nao inclui jacobiano, logo o maximo e o MAP na escala original). As series das
replicas da biblioteca sao empilhadas num unico GP (mapa comum: o caso u = 1 do modelo
hierarquico, o unico estimavel quando a replica prevista esta fora da biblioteca).
Variante com tempo: o dia do experimento entra como coordenada adicional (forca externa conhecida).
Previsao: normal na escala logit, quantis transformados de volta por expit.
"""
import math
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy.special import expit, gammaln

S_PHI = math.pi / math.sqrt(12.0)      # escala da meia-normal (inversos de comprimento)
AB = 1.1


def _logbeta_pdf(u, a=AB, b=AB):
    return (a - 1) * np.log(u) + (b - 1) * np.log1p(-u) - (gammaln(a) + gammaln(b) - gammaln(a + b))


class GP:
    def __init__(self, X, y, nsub=400, seed=0):
        """Hiperparametros no MAP calculado numa subamostra aleatoria de ate nsub pontos da
        biblioteca (para poupar tempo); a preditiva condiciona na biblioteca inteira."""
        self.lo = X.min(0); self.C = np.maximum(X.max(0) - X.min(0), 1e-9)
        self.Xall = (X - self.lo) / self.C
        self.mu = y.mean(); self.yall = y - self.mu; self.vy = max(self.yall.var(), 1e-8)
        n, p = self.Xall.shape
        idx = np.arange(n) if n <= nsub else np.sort(np.random.default_rng(seed).choice(n, nsub, replace=False))
        self.X, self.y = self.Xall[idx], self.yall[idx]
        self.D2 = np.stack([(self.X[:, l][:, None] - self.X[:, l][None, :]) ** 2 for l in range(p)])

    def _unpack(self, par):
        p = self.X.shape[1]
        phi = np.exp(par[:p]); ut, us = expit(par[p]), expit(par[p + 1])
        return phi, ut, us

    def negpost(self, par):
        phi, ut, us = self._unpack(par)
        n, p = self.X.shape
        tau2, sig2 = ut * self.vy, us * self.vy
        E = np.tensordot(phi ** 2, self.D2, axes=1)
        K0 = np.exp(-E)
        Cm = tau2 * K0 + (sig2 + 1e-8 * self.vy) * np.eye(n)
        try:
            cf = cho_factor(Cm, lower=True, check_finite=False)
        except np.linalg.LinAlgError:
            return 1e300, np.zeros_like(par)
        al = cho_solve(cf, self.y, check_finite=False)
        logdet = 2 * np.sum(np.log(np.diag(cf[0])))
        ll = -0.5 * self.y @ al - 0.5 * logdet - 0.5 * n * math.log(2 * math.pi)
        lp = np.sum(-phi ** 2 / (2 * S_PHI ** 2)) + _logbeta_pdf(ut) + _logbeta_pdf(us)
        # gradiente
        Ci = cho_solve(cf, np.eye(n), check_finite=False)
        W = np.outer(al, al) - Ci                                 # dL/dC = W/2
        g = np.empty_like(par)
        tK = tau2 * K0
        for l in range(p):
            dC = tK * (-2.0 * phi[l] ** 2 * self.D2[l])           # d/d log phi_l
            g[l] = 0.5 * np.sum(W * dC) - phi[l] ** 2 / S_PHI ** 2
        # d/d logit(ut): dtau2 = vy * ut(1-ut)
        g[p] = 0.5 * np.sum(W * K0) * self.vy * ut * (1 - ut) + ((AB - 1) * (1 - ut) - (AB - 1) * ut)
        g[p + 1] = 0.5 * np.trace(W) * self.vy * us * (1 - us) + ((AB - 1) * (1 - us) - (AB - 1) * us)
        f = -(ll + lp)
        return f, -g

    def fit(self, inits=None):
        p = self.X.shape[1]
        inits = inits or [np.r_[np.zeros(p), 0.0, -1.5]]
        best = None
        for x0 in inits:
            r = minimize(self.negpost, x0, jac=True, method="L-BFGS-B",
                         bounds=[(-6, 4)] * p + [(-8, 8), (-10, 8)], options=dict(maxiter=200))
            if best is None or r.fun < best.fun:
                best = r
        self.par = best.x
        phi, ut, us = self._unpack(best.x)
        self.phi, self.tau2, self.sig2 = phi, ut * self.vy, us * self.vy
        self.X, self.y = self.Xall, self.yall; self.D2 = None
        n = len(self.y)
        E = np.zeros((n, n))
        for l in range(self.X.shape[1]):
            E += (phi[l] ** 2) * (self.X[:, l][:, None] - self.X[:, l][None, :]) ** 2
        K = self.tau2 * np.exp(-E) + (self.sig2 + 1e-8 * self.vy) * np.eye(n)
        self.cf = cho_factor(K, lower=True, check_finite=False)
        self.al = cho_solve(self.cf, self.y, check_finite=False)
        return self

    def predict(self, Xp):
        Xs = (Xp - self.lo) / self.C
        E = np.zeros((len(Xs), len(self.X)))
        for l in range(Xs.shape[1]):
            E += (self.phi[l] ** 2) * (Xs[:, l][:, None] - self.X[:, l][None, :]) ** 2
        Ks = self.tau2 * np.exp(-E)
        m = Ks @ self.al + self.mu
        v = cho_solve(self.cf, Ks.T, check_finite=False)
        var = np.maximum(self.tau2 - np.sum(Ks * v.T, 1), 0.0) + self.sig2
        return m, np.sqrt(var)
