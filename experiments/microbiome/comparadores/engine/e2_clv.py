"""Lotka-Volterra composicional (cLV; Joseph, Shenhav, Xavier, Halperin & Pe'er 2020, PLoS Comput
Biol 16:e1007917) para comparacao.

Composicao de D componentes (os taxons mais abundantes do tratamento, a ASV-alvo e o resto
agregado), suavizada aditivamente (eps = 1e-3, como no artigo) e renormalizada. Com o
denominador r (componente cujo log tem a menor variancia das diferencas de um dia na
biblioteca, como no artigo), o modelo discreto de passo diario e
    alr_i(t+1) - alr_i(t) = g_i + sum_{j != r} A_ij pi_j(t) + e_i(t),   e ~ N(0, Sigma),
ajustado por regressao ridge (penalidade so nas interacoes; o artigo usa rede elastica ou ridge
com validacao cruzada; aqui a penalidade e escolhida na validacao, como os demais metodos).
Previsao a h dias: simulacao de Monte Carlo do modelo a partir da composicao observada na origem
(Sigma estimada dos residuos), quantis empiricos da abundancia relativa da ASV-alvo.
"""
import numpy as np

EPS = 1e-3


def suaviza(P):
    D = P.shape[1]
    return (P + EPS) / (1.0 + D * EPS)


def desfaz(P):
    D = P.shape[-1]
    return np.clip(P * (1.0 + D * EPS) - EPS, 0.0, 1.0)


class CLV:
    def __init__(self, comp, seg, tc, lib_rows):
        """comp: (n, D) composicao bruta (linhas alinhadas com a serie), seg/tc: replica e dia,
        lib_rows: indices das linhas que podem entrar na biblioteca (replicas da biblioteca)."""
        self.D = comp.shape[1]
        ok = np.all(np.isfinite(comp), 1)
        P = np.where(ok[:, None], comp, 1.0 / self.D)
        P = P / P.sum(1, keepdims=True)
        self.P = suaviza(P); self.ok = ok
        lr = np.asarray(lib_rows)
        nxt = lr + 1
        good = (nxt < len(seg))
        nxt = np.where(good, nxt, lr)
        good &= (seg[nxt] == seg[lr]) & (tc[nxt] - tc[lr] == 1) & ok[lr] & ok[nxt]
        self.t0, self.t1 = lr[good], nxt[good]
        L = np.log(self.P)
        dl = L[self.t1] - L[self.t0]
        self.r = int(np.argmin(dl.var(0)))                 # denominador
        self.idx = [j for j in range(self.D) if j != self.r]
        A0 = L[:, self.idx] - L[:, [self.r]]               # alr
        self.alr = A0
        Y = A0[self.t1] - A0[self.t0]
        X = np.c_[np.ones(len(self.t0)), self.P[self.t0][:, self.idx]]
        self.X, self.Y = X, Y

    def ajusta(self, lam):
        X, Y = self.X, self.Y
        R = lam * np.eye(X.shape[1]); R[0, 0] = 0.0
        B = np.linalg.solve(X.T @ X + R + 1e-10 * np.eye(X.shape[1]), X.T @ Y)
        E = Y - X @ B
        S = np.cov(E.T) if E.shape[1] > 1 else np.atleast_2d(E.var())
        S = 0.9 * S + 0.1 * np.diag(np.diag(S)) + 1e-10 * np.eye(S.shape[0])
        return B, np.linalg.cholesky(S)

    def simula(self, B, Lc, row, h, alvo, M, rng):
        """Quantis nao: devolve M amostras da abundancia relativa (bruta) do componente alvo."""
        a = np.repeat(self.alr[row][None, :], M, 0)
        for _ in range(h):
            full = np.zeros((M, self.D)); full[:, self.idx] = a
            ex = np.exp(full - full.max(1, keepdims=True)); pi = ex / ex.sum(1, keepdims=True)
            a = a + np.c_[np.ones(M), pi[:, self.idx]] @ B + rng.standard_normal((M, len(self.idx))) @ Lc.T
        full = np.zeros((M, self.D)); full[:, self.idx] = a
        ex = np.exp(full - full.max(1, keepdims=True)); pi = ex / ex.sum(1, keepdims=True)
        return desfaz(pi)[:, alvo]
