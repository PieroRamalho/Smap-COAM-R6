"""Complete missing delay coordinates with a zero-inflated beta ARMA(2,1).

Only past values of the same replicate are used. Outcomes and current values
keep their missing entries: `mask` and `get` read the completed array for the
delays alone. See protocol/IMPUTATION-2026-12-22.md.
"""
if __package__:
    from . import design, engine
    from .design import *
else:
    import design, engine
    from design import *


def recursion(y, train, statistic='median'):
    """Fill every replicate from a model estimated on complete library pairs."""
    m = mask(y, 1, 2, 1) & train
    f = engine.Fit(y, 1, 2, 1, m, m, True, True, presence=False)
    x = design.link(get(y, 1, 2, 1, m)[0])
    loc, scale = x.mean(0), np.maximum(x.std(0), .0001)
    b, d, phi = f.b[:3], f.b[-2], np.exp(f.b[-1])
    u = design.link(y)
    out = y.copy()
    for r in range(len(y)):
        past = 0.
        for t in range(1, y.shape[1]):
            if not np.isfinite(out[r, t-1]):
                past = 0.
                continue
            second = out[r, t-2] if t > 1 and np.isfinite(out[r, t-2]) else out[r, t-1]
            v = np.r_[1., (design.link(np.r_[out[r, t-1], second]) - loc) / scale]
            eta = v @ b + d * past
            if np.isfinite(y[r, t]):
                past = u[r, t] - eta if y[r, t] > 0 or not f.zib else 0.
                continue
            past = 0.
            mu = expit(np.clip(eta, -20, 20))
            p = expit(v @ f.a) if f.zib else 0.
            if statistic == 'mean':
                out[r, t] = (1 - p) * mu
            else:
                out[r, t] = betaincinv(mu*phi, (1-mu)*phi, (.5-p)/(1-p)) if p < .5 else 0.
    return out


def last(y):
    """Carry the last observed value forward. Used as a sensitivity check."""
    out = y.copy()
    for t in range(1, y.shape[1]):
        gap = ~np.isfinite(out[:, t])
        out[gap, t] = out[gap, t-1]
    return out


@lru_cache(None)
def _pair(name, fold, k, *cutoffs):
    y = data()[name]
    parts = partition(y, fold, k)
    if CFG['imputation'] == 'last':
        return (completed(y, last(y)),) * 2
    return tuple(completed(y, recursion(y, np.broadcast_to(part, y.shape))) for part in (parts[0], parts[2]))


def series(name, fold, k):
    """Observations for the selection stage and for the test stage."""
    if CFG.get('imputation', 'none') == 'none':
        y = data()[name]
        return y, y
    return _pair(name, fold, k, design.EPS, engine.EPS)
