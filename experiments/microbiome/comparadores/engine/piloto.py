"""Motor comum dos pilotos unitarios: localizacao no estado (S-map) e no tempo para series em (0,1).

Para cada serie, horizonte h, bloco e parte (val/test) calcula, com a mesma biblioteca e o mesmo
desenho, a CRPS de cada configuracao (theta, H) de quatro familias:
  beta, kw   verossimilhanca local de Ferrari-Cribari (beta, media) e Kumaraswamy (mediana),
             logit(mu) = s(t+h) + z' c, pesos w_i = exp(-2 theta d_i/dbar) * 0.5**(idade_i/H)
             (theta = 0, H = inf: modelo global betaAR/KAR direto; theta = 0, H finito: global com
             desconto no tempo; theta > 0: S-map; os dois: tempo e estado), lambda = 0;
  ln         o mesmo desenho e os mesmos pesos com erro normal na escala logit (logito-normal),
             para separar o efeito da familia unitaria do efeito do desenho;
  smap       S-map classico de EDM na escala original (defasagens de y, sem sazonalidade,
             preditiva normal truncada em [0,1]), theta na grade e H = inf;
e a persistencia na escala logit com quantis empiricos das variacoes de h passos (pers).

Formato de entrada (CSV padrao de cada caso): serie, seg, tc, y [, fase]
  serie  nome da serie;  seg  segmento contiguo (replica ou trecho);  tc  coordenada de tempo
  (anos ou dias, passo regular dentro do segmento);  y  proporcao em [0,1].
A configuracao (cfg, JSON) define horizontes, defasagem tau, grade de E, thetas, meias-vidas,
periodo sazonal, blocos e o modo do peso no tempo:
  'idade': idade = (inicio do bloco) - tc(alvo)   (serie unica, previsao fora da amostra)
  'abs'  : idade = |tc(alvo previsto) - tc(alvo da biblioteca)|   (replicas: estagio sucessional)
"""
import os, sys, json, time, math
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smap_anchor import design, Data, global_fit, fit, quantiles, point, TAUS, TRUNC, crps_q  # noqa: E402

ZT = norm.ppf(TAUS)
I05, I95 = int(np.argmin(abs(TAUS - 0.05))), int(np.argmin(abs(TAUS - 0.95)))
FAMS_ML = ("beta", "kw")


# ------------------------------------------------------------------ dados
class Serie:
    def __init__(self, nome, seg, tc, y, eps):
        self.nome = nome
        self.seg = np.asarray(seg, int); self.tc = np.asarray(tc, float)
        y = np.asarray(y, float)
        self.ok = np.isfinite(y)
        self.y = np.clip(np.where(self.ok, y, 0.5), eps, 1 - eps)
        self.z = np.log(self.y / (1 - self.y))
        self.n = len(y)


def ler_series(caminho, eps):
    import pandas as pd
    D = pd.read_csv(caminho)
    out = {}
    for nome, g in D.groupby("serie", sort=False):
        g = g.sort_values(["seg", "tc"])
        out[str(nome)] = Serie(str(nome), g.seg.values, g.tc.values, g.y.values, eps)
    return out


def linhas_validas(S, E, tau, h):
    """Origens r com defasagens r - j tau (j < E) e alvo r + h no mesmo segmento e observados."""
    n = S.n; r = np.arange(n)
    ok = np.ones(n, bool)
    for j in range(E):
        k = r - j * tau
        ok &= (k >= 0)
        kk = np.clip(k, 0, n - 1)
        ok &= (S.seg[kk] == S.seg) & S.ok[kk]
    k = r + h; kk = np.clip(k, 0, n - 1)
    ok &= (k < n) & (S.seg[kk] == S.seg) & S.ok[kk]
    return r[ok]


def blocos(cfg, S, h, E):
    """Lista de (bloco, parte, lib, pred, ref) com linhas de origem. ref = inicio do bloco (modo idade)."""
    tau = cfg["tau"]; passo = cfg.get("passo", 1)
    R = linhas_validas(S, E, tau, h)
    tA = S.tc[np.minimum(R + h, S.n - 1)]                       # tempo do alvo
    out = []
    if cfg["desenho"] == "janelas":
        for b, (v0, t0, t1) in enumerate(cfg["blocos"]):
            for parte, (a, z0, z1) in (("val", (v0, v0, t0)), ("test", (t0, t0, t1))):
                lib = R[tA < a]
                pred = R[(tA >= z0) & (tA < z1)][::passo]
                if len(lib) > 20 and len(pred) > 0:
                    out.append((b, parte, lib, pred, a))
    else:                                                       # replicas: deixa uma replica de fora
        segs = np.unique(S.seg)
        for b, sk in enumerate(segs):
            sv = segs[(b + 1) % len(segs)]
            sR = S.seg[R]
            for parte, alvo, fora in (("val", sv, (sk, sv)), ("test", sk, (sk,))):
                lib = R[~np.isin(sR, fora)]
                pred = R[sR == alvo]
                pred = pred[tA[np.searchsorted(R, pred)] >= cfg.get("tc_min_pred", -np.inf)][::passo]
                if len(lib) > 20 and len(pred) > 0:
                    out.append((b, parte, lib, pred, None))
    return out


def sazonal(cfg, S, lib, h):
    """Offset s(t) na escala logit: harmonicos (periodo P em unidades de tc) ajustados por MQO
    nos alvos da biblioteca; sem sazonalidade, so o intercepto."""
    P, K = cfg.get("P"), cfg.get("K", 0)
    cols = [np.ones(S.n)]
    if P and K:
        f = 2 * np.pi * S.tc / P
        for k in range(1, K + 1):
            cols += [np.cos(k * f), np.sin(k * f)]
    X = np.column_stack(cols)
    t = lib + h
    b = np.linalg.lstsq(X[t], S.z[t], rcond=None)[0]
    return X @ b


def embed(v, rows, E, tau):
    return np.column_stack([v[rows - j * tau] for j in range(E)])


# ------------------------------------------------------------------ escolha de E (simplex)
def escolhe_E(cfg, S, h):
    """E por projecao simplex (Sugihara & May 1990) nas anomalias logit da biblioteca do primeiro
    bloco de validacao, exclusao temporal de raio h no mesmo segmento. Devolve (E, {E: rho})."""
    tau = cfg["tau"]; rhos = {}
    rng = np.random.default_rng(1)
    for E in cfg["E_grid"]:
        bl = [b for b in blocos(cfg, S, h, E) if b[1] == "val"]
        if not bl:
            continue
        lib = bl[0][2]
        s = sazonal(cfg, S, lib, h); a = S.z - s
        X = embed(a, lib, E, tau); yv = a[lib + h]
        q = lib if len(lib) <= 1500 else np.sort(rng.choice(lib, 1500, replace=False))
        Xq = embed(a, q, E, tau)
        pr = np.empty(len(q))
        for c0 in range(0, len(q), 400):
            D = cdist(Xq[c0:c0 + 400], X)
            qq = q[c0:c0 + 400]
            excl = (np.abs(qq[:, None] - lib[None, :]) <= h + (E - 1) * tau) & (S.seg[qq][:, None] == S.seg[lib][None, :])
            D[excl] = np.inf
            k = E + 1
            idx = np.argpartition(D, k, axis=1)[:, :k]
            dk = np.take_along_axis(D, idx, 1)
            o = np.argsort(dk, 1); idx = np.take_along_axis(idx, o, 1); dk = np.take_along_axis(dk, o, 1)
            w = np.exp(-dk / np.maximum(dk[:, :1], 1e-12)); w /= w.sum(1, keepdims=True)
            pr[c0:c0 + 400] = (w * yv[idx]).sum(1)
        obs = a[q + h]
        rhos[E] = float(np.corrcoef(pr, obs)[0, 1])
    Eb = max(rhos, key=rhos.get)
    return Eb, rhos


# ------------------------------------------------------------------ ajustes
def _q_beta_kw(fam, eta, rho):
    return quantiles(fam, eta, rho)


def wls(Z, yv, w):
    sw = np.sqrt(w)
    c = np.linalg.lstsq(Z * sw[:, None], yv * sw, rcond=None)[0]
    r = yv - Z @ c
    wn = w / w.sum(); neff = 1.0 / np.sum(wn ** 2)
    s2 = np.sum(wn * r ** 2) * neff / max(neff - Z.shape[1], 1.0)
    return c, math.sqrt(max(s2, 1e-12))


def roda_tarefa(cfg, S, h, E, bloco, parte, lib, pred, ref):
    np.seterr(all="ignore")
    tau = cfg["tau"]
    THETAS = [float(t) for t in cfg["thetas"]]                 # inclui 0
    HL = [float(x) for x in cfg["meias_vidas"]]                # 0 = sem desconto
    modo = cfg.get("modo_tempo", "idade")
    fams = [f for f in cfg.get("familias", ["beta", "kw", "ln"])]
    s = sazonal(cfg, S, lib, h); a = S.z - s
    Xl, Xp = embed(a, lib, E, tau), embed(a, pred, E, tau)
    Zl, Zp = design(Xl, Xp)
    tl = lib + h; tp = pred + h
    d = Data(S.y[tl]); off = s[tl]; zl = S.z[tl]
    obs = S.y[tp]
    M = len(pred)
    Dd = cdist(Xp, Xl); dbar = Dd.mean(1)
    # pesos no tempo
    if modo == "idade":
        idade = ref - S.tc[tl]
        TW = {H: (np.ones(len(tl)) if H == 0 else 0.5 ** (idade / H)) for H in HL}
    keys = []
    for f in fams:
        for th in THETAS:
            for H in HL:
                keys.append(f"{f}|{th:g}|{H:g}")
    keys += [f"smap|{th:g}|0" for th in THETAS] + ["pers|0|0"]
    kidx = {k: j for j, k in enumerate(keys)}
    CR = np.full((len(keys), M), np.nan, np.float32)
    PT = np.full((len(keys), M), np.nan, np.float32)
    CV = np.zeros((len(keys), M), np.int8)

    def guarda(key, i, Q, p):
        j = kidx[key]
        if np.all(np.isfinite(Q)):
            Q = np.maximum.accumulate(np.clip(Q, 0.0, 1.0))
            CR[j, i] = crps_q(Q[None, :], np.array([obs[i]]))[0]
            PT[j, i] = p
            CV[j, i] = int(Q[I05] <= obs[i] <= Q[I95])

    # ajustes globais (theta = 0) compartilhados no modo 'idade'
    vg = {}; vt = {}
    for f in fams:
        if f == "ln":
            vg[f] = wls(Zl, zl - off, np.ones(len(tl)))
            if modo == "idade":
                vt[f] = {H: (vg[f] if H == 0 else wls(Zl, zl - off, TW[H])) for H in HL}
        else:
            try:
                vg[f] = global_fit(f, Zl, d, off)[0]
            except Exception:                                   # noqa: BLE001
                vg[f] = None
            if modo == "idade" and vg[f] is not None:
                vt[f] = {}
                for H in HL:
                    if H == 0:
                        vt[f][H] = vg[f]
                    else:
                        w = TW[H]
                        try:
                            vt[f][H] = fit(f, Zl, d, off, w / w.sum(), vg[f].copy())
                        except Exception:                       # noqa: BLE001
                            vt[f][H] = vg[f]
    # S-map classico na escala original
    Yl = embed(S.y, lib, E, tau); Yp = embed(S.y, pred, E, tau)
    ZYl, ZYp = design(Yl, Yp)
    DY = cdist(Yp, Yl); dYbar = DY.mean(1)
    # persistencia logit
    dlt = S.z[tl] - S.z[lib]
    qd = np.quantile(dlt, TAUS)

    for i in range(M):
        eta_off = s[tp[i]]
        if modo == "abs":
            idade = np.abs(S.tc[tp[i]] - S.tc[tl])
            TWi = {H: (np.ones(len(tl)) if H == 0 else 0.5 ** (idade / H)) for H in HL}
        else:
            TWi = TW
        for f in fams:
            if f != "ln" and vg[f] is None:
                continue
            for H in HL:
                # theta = 0 (global, com ou sem desconto)
                if modo == "idade":
                    v0 = vt[f][H]
                else:
                    if H == 0:
                        v0 = vg[f]
                    elif f == "ln":
                        v0 = wls(Zl, zl - off, TWi[H])
                    else:
                        w = TWi[H]
                        try:
                            v0 = fit(f, Zl, d, off, w / w.sum(), vg[f].copy())
                        except Exception:               # noqa: BLE001
                            v0 = vg[f]
                for th in THETAS:
                    if th == 0:
                        v = v0
                    else:
                        w = np.exp(-2.0 * th * Dd[i] / dbar[i]) * TWi[H]
                        k = w > TRUNC * w.max()
                        if f == "ln":
                            v = wls(Zl[k], zl[k] - off[k], w[k])
                        else:
                            ww = w[k] / w[k].sum()
                            try:
                                v = fit(f, Zl[k], d.sub(k), off[k], ww, v0.copy())
                            except Exception:           # noqa: BLE001
                                continue
                    key = f"{f}|{th:g}|{H:g}"
                    if f == "ln":
                        c, sg = v
                        eta = eta_off + Zp[i] @ c
                        Q = 1.0 / (1.0 + np.exp(-(eta + sg * ZT)))
                        guarda(key, i, Q, 1.0 / (1.0 + np.exp(-eta)))
                    else:
                        eta = eta_off + Zp[i] @ v[:-1]
                        guarda(key, i, quantiles(f, eta, v[-1]), point(f, eta, v[-1]))
        # S-map classico
        for th in THETAS:
            w = np.ones(len(tl)) if th == 0 else np.exp(-2.0 * th * DY[i] / dYbar[i])
            k = w > TRUNC * w.max()
            c, sg = wls(ZYl[k], S.y[tl][k], w[k])
            m = ZYp[i] @ c
            guarda(f"smap|{th:g}|0", i, m + sg * ZT, m)
        # persistencia
        guarda("pers|0|0", i, 1.0 / (1.0 + np.exp(-(S.z[pred[i]] + qd))), S.y[pred[i]])
    return dict(keys=np.array(keys), crps=CR, pt=PT, cov=CV, obs=obs.astype(np.float32),
                tc=S.tc[tp], seg=S.seg[tp], E=E, nlib=len(lib))


# ------------------------------------------------------------------ execucao paralela
_G = {}


def _init(cfg_path, dados_path):
    np.seterr(all="ignore")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    _G["cfg"] = cfg
    _G["S"] = ler_series(dados_path, cfg.get("eps", 1e-3))
    _G["E"] = json.load(open(os.path.join(cfg["saida"], "E_escolhido.json"), encoding="utf-8"))


def _nome(cfg, serie, h, b, parte):
    seguro = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in serie)
    return os.path.join(cfg["saida"], "prev", f"{seguro}__h{h}__b{b}__{parte}.npz")


def _job(job):
    serie, h, b, parte = job
    t = time.time()
    cfg, S = _G["cfg"], _G["S"][serie]
    if os.path.exists(_nome(cfg, serie, h, b, parte)):          # feito por outra instancia
        return job, 0.0, -1
    E = _G["E"][f"{serie}|{h}"]["E"]
    for bb, pp, lib, pred, ref in blocos(cfg, S, h, E):
        if bb == b and pp == parte:
            r = roda_tarefa(cfg, S, h, E, b, parte, lib, pred, ref)
            fn = _nome(cfg, serie, h, b, parte)
            np.savez_compressed(fn + ".tmp.npz", seconds=time.time() - t, **r)
            os.replace(fn + ".tmp.npz", fn)
            return job, time.time() - t, len(pred)
    return job, 0.0, 0


def executa(cfg_path, dados_path, nproc=None):
    from multiprocessing import Pool
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    os.makedirs(os.path.join(cfg["saida"], "prev"), exist_ok=True)
    S = ler_series(dados_path, cfg.get("eps", 1e-3))
    so = cfg.get("series")
    if so:
        S = {k: v for k, v in S.items() if k in so}
    fE = os.path.join(cfg["saida"], "E_escolhido.json")
    Ech = json.load(open(fE, encoding="utf-8")) if os.path.exists(fE) else {}
    jobs = []
    for nome, Sx in S.items():
        for h in cfg["horizontes"]:
            key = f"{nome}|{h}"
            if key not in Ech:
                E, rhos = escolhe_E(cfg, Sx, h)
                Ech[key] = {"E": int(E), "rho": {str(k): v for k, v in rhos.items()}}
                print(f"E {key}: {E}  rho={ {k: round(v, 3) for k, v in rhos.items()} }", flush=True)
            for b, parte, lib, pred, ref in blocos(cfg, Sx, h, Ech[key]["E"]):
                jobs.append((nome, h, b, parte))
    json.dump(Ech, open(fE, "w", encoding="utf-8"), indent=1)
    jobs = [j for j in jobs if not os.path.exists(_nome(cfg, *j))]
    if os.environ.get("ORDEM") == "inversa":                     # segunda instancia: comeca pelo fim
        jobs.reverse()
    nproc = nproc or int(os.environ.get("NPROC", "0")) or max(1, (os.cpu_count() or 2) - 1)
    print(f"{len(jobs)} tarefas, {nproc} processos", flush=True)
    t0 = time.time()
    if not jobs:
        return
    with Pool(nproc, initializer=_init, initargs=(cfg_path, dados_path)) as pool:
        for k, (job, sec, m) in enumerate(pool.imap_unordered(_job, jobs), 1):
            print(f"[{k}/{len(jobs)}] {job} M={m} {sec:.0f}s (decorrido {(time.time()-t0)/60:.1f} min)", flush=True)
    print("ok", flush=True)
