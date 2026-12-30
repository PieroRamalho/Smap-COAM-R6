"""Repeat the seven-replicate simulation without the lower limit of the beta likelihood.

The delay coordinates, the trajectories, the grids and the targets are those of the main
study. Only the limit applied to the positive responses inside the likelihood changes. The
fits with the original limit are repeated as a check. Writes one row per panel, limit and
procedure to floor_scores.csv, with the count of positive responses below the limit.
"""
import os

import engine
import simulation as S
from study import *

PROCEDURES = dict(GLOBAL='G', TIME='T', LOCAL='L', TS='J')
LIMITS = (CFG['positive_epsilon'], 1e-300)


def control(job):
    law, panel = job
    y, *_ = S.generate(law, panel)
    masks = [mask(y, 1, CFG['E'], CFG['tau']) & m for m in partition(y, 0, 7)]
    r, t = np.nonzero(masks[2])
    response = y[r, t+1]
    families = [('B', False, False), ('BM', False, True)] if law == 'M' else [('Z', True, False), ('ZM', True, True)]
    rows = []
    for limit in LIMITS:
        engine.EPS = limit
        pred, chosen, _ = choose(y, 1, [(CFG['E'], CFG['tau'])], masks, families, CFG['half_lives'])
        for label, _, error in families:
            for mode, name in PROCEDURES.items():
                k = label+'_'+mode
                rows.append(dict(law=law, panel=panel, limit=limit, procedure=name+('r' if error else ''),
                                 crps=pred[k]['loss'].mean(), theta=chosen[k]['theta'], H=chosen[k]['H'],
                                 testopt=chosen[k]['testopt'], positive=int((response > 0).sum()),
                                 below=int(((response > 0) & (response < LIMITS[0])).sum())))
    engine.EPS = LIMITS[0]
    return rows


def main():
    jobs = [(law, i) for i in range(CFG['panels']) for law in CFG['laws']]
    with mp.Pool(int(os.environ.get('WORKERS', '1'))) as pool:
        rows = sum(pool.imap(control, jobs), [])
    pd.DataFrame(rows).to_csv(D/'floor_scores.csv', index=False)


if __name__ == '__main__':
    main()
