"""Post-selection diagnostics for signed gaps to interior quantile nodes."""
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import betainc, betaincc, betaln, betaincinv

GRIDS = (39, 40)
CAPS = (1e-5, 1e-6, 1e-4)


def example():
    """Split the exact uniform-truth loss difference using one step for both grids."""
    with localcontext() as ctx:
        ctx.prec = 56
        p = 1 / D(50).sqrt()
        def gap(n):
            return D(round((n+1)*p))/(n+1)-p
        s = 2 * abs(gap(19600))
        def q(v, z):
            return (max(v-z, D(0))/(1-z)).sqrt()
        rows = []
        for n in (19600, 19601):
            nearest = round((n+1)*p)
            total = D(0)
            for j in range(1, n+1):
                v = D(j)/(n+1)
                before, after = q(v, p), q(v, p-s)
                term = (after-before)*(after+before-2*v)/(n*s)
                total += term
                if j == nearest:
                    node = term
            rows.append(dict(levels=n, nearest=nearest, step=str(s), gap=str(gap(n)),
                             node=float(node), rest=float(total-node), total=float(total)))
    return rows


def read_forecasts(code):
    pieces = []
    for folder in sorted((code/"micro").glob("*_1_7")):
        df = pd.read_csv(folder/"test.csv", float_precision="round_trip")
        frame = df[["serie", "fold", "rep", "day", "y", "Z_TS", "ZM_TS"]].copy()
        with np.load(folder/"forecast.npz", allow_pickle=False) as z:
            for key in ("Z_TS", "ZM_TS"):
                for v in ("mu", "p", "phi"):
                    col = key + "_" + v
                    frame[col] = z[col]
        pieces.append(frame)
    data = pd.concat(pieces, ignore_index=True)
    assert not data.duplicated(["serie","fold","rep","day"]).any()
    assert np.isfinite(data.drop(columns="serie")).all().all()
    return data


def parameters(data, model):
    mu, p, phi = (data[model+"_"+k].to_numpy() for k in ("mu","p","phi"))
    a = mu*phi
    b = phi-a
    y = data.y.to_numpy()
    v = 2*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/phi
    dy = y*(2*betainc(a,b,y)-1)+mu*(1-2*betainc(a+1,b,y))
    loss = p*y+(1-p)*dy-p*(1-p)*mu-(1-p)**2*v
    np.testing.assert_allclose(loss, data[model], rtol=1e-10, atol=0)
    return p, mu, a, b, v


def interior_gap(p, n):
    # Ties go to the lower interior index. Endpoints are never scoring nodes.
    j = np.clip(np.ceil((n+1)*p-0.5), 1, n)
    return j/(n+1)-p


def grid_quantiles(p, a, b, n):
    v = np.arange(1, n+1)/(n+1)
    r = np.divide(v-p[:,None], 1-p[:,None], out=np.zeros((len(p), n)),
                  where=p[:,None]<1)
    return v, betaincinv(a[:,None], b[:,None], r.clip(0,1))


def loss(y, v, q):
    u = y[:,None]-q
    return 2*((v-(u<0))*u).mean(1)


def paired_loss(y, v, one, other):
    pos = np.maximum(one,y[:,None])-np.maximum(other,y[:,None])
    neg = np.minimum(one,y[:,None])-np.minimum(other,y[:,None])
    return 2*((1-v)*pos-v*neg).mean(1)


def grid_slope(y, v, q0, q1, step):
    # Twice the pinball difference on each side of the kink at the observed y.
    cut = y[:,None]
    diff = q1-q0
    delta = np.where(q0 >= cut, (1-v)*diff,
                     np.where(q1 <= cut, -v*diff, (1-v)*(q1-cut) - v*(cut-q0)))
    return 2*delta.mean(1)/step


def small_step(y, nodes, p, a, b, step, order=8):
    """Integrate the quantile derivative when subtracting endpoints loses precision."""
    roots, weights = np.polynomial.legendre.leggauss(order)
    t = p[:,None,None] - step[:,None,None]*(1+roots)/2
    levels = (nodes[None,:,None]-t)/(1-t)
    u, w = a[:,None,None], b[:,None,None]
    z = betaincinv(u,w,levels)
    tail = betaincinv(w,u,(1-nodes[None,:,None])/(1-t))
    assert ((z>0) & (tail>0)).all()
    inv = np.exp(betaln(u,w) - (u-1)*np.log(z) - (w-1)*np.log(tail))
    speed = (1-nodes[None,:,None]) * inv / (1-t)**2
    slope = (((z>y[:,None,None])-nodes[None,:,None])*speed*weights).sum(2).mean(1)
    return slope


def exact_slope(y, p, mu, a, b, v, step):
    return (2*(1-p)+step)*(mu-v) - 2*(mu*betainc(a+1,b,y)+y*betaincc(a,b,y))


def orders(base, approx):
    assert np.isfinite(base).all() and np.isfinite(approx).all()
    return dict(n=len(base), opposite=int(np.sum(base*approx < 0)),
                integral_ties=int(np.sum(base == 0)), grid_ties=int(np.sum(approx == 0)),
                grid_only_ties=int(np.sum((approx == 0) & (base != 0))))


def stats(base, approx):
    err = np.abs(base-approx)
    return dict(**orders(base, approx), median=float(np.median(err)),
                p95=float(np.quantile(err, .95)), max_abs=float(err.max()))


def measure(code, output):
    df = read_forecasts(code)
    y = df.y.to_numpy()
    p, mu, a, b, v = parameters(df, "ZM_TS")
    q, plain_mu, aa, _, _ = parameters(df, "Z_TS")
    # Match evaluate.grid exactly for the order comparison.
    bb = (1-plain_mu)*df.Z_TS_phi.to_numpy()
    grid_b = (1-mu)*df.ZM_TS_phi.to_numpy()
    keep = (p>0) & (p<1) & (a>1)
    ids = ["serie","fold","rep","day","y"]
    fixed = df[ids].copy()
    fixed["integral"] = df.ZM_TS - df.Z_TS
    local = df.loc[keep, ids].copy()
    record = dict(example=example(), fixed={}, local={}, eligible=int(keep.sum()),
                  positive=int(np.sum(keep & (y>0))), series=int(local.serie.nunique()),
                  rows=len(df), boundary=int(np.sum((p==0)|(p==1))),
                  excluded_shape=int(np.sum((p>0)&(p<1)&(a<=1))))
    grids = {}
    for n in GRIDS:
        nodes, start = grid_quantiles(p, a, grid_b, n)
        _, plain = grid_quantiles(q, aa, bb, n)
        col = "grid"+str(n)
        fixed[col] = paired_loss(y,nodes,start,plain)
        np.testing.assert_allclose(fixed[col],loss(y,nodes,start)-loss(y,nodes,plain),
                                   atol=1e-14,rtol=1e-12)
        avg = fixed.groupby("serie")[["integral", col]].mean()
        record["fixed"][col] = dict(origins=orders(fixed.integral, fixed[col]),
                                     series=orders(avg.integral, avg[col]))
        opposite = (fixed.integral*fixed[col] < 0)
        clear = (abs(fixed.integral)>1e-12) & (abs(fixed[col])>1e-12)
        flat = (p>=nodes[-1]) & (q>=nodes[-1])
        assert (fixed.loc[flat,col]==0).all()
        record["fixed"][col]["origins"].update(clear=int((opposite & clear).sum()),
                                                both_all_zero=int(flat.sum()))
        grids[n] = nodes, start[keep]
    fixed.to_csv(output/"delta_fixed.csv",index=False)
    y,p,mu,a,b,v,grid_b = (values[keep] for values in (y,p,mu,a,b,v,grid_b))
    small = p < 2e-8
    record["small_p"] = int(small.sum())
    local["p"], local["a"], local["b"] = p,a,b
    for n in GRIDS:
        local["delta"+str(n)] = interior_gap(p,n)
    g = 40*np.abs(local.delta39.to_numpy())
    take = 41*np.abs(local.delta40.to_numpy()) > g
    threshold = np.quantile(g,.1)
    near = g <= threshold
    record.update(choose40=int(take.sum()), threshold=float(threshold))
    local["choose40"] = take
    local["near"] = near
    for cap in CAPS:
        step = np.minimum(cap, p/2)
        key = f"{cap:.0e}"
        true = exact_slope(y,p,mu,a,b,v,step)
        local["s_"+key] = step
        local["integral_"+key] = true
        trials = {}
        for n in GRIDS:
            nodes, start = grids[n]
            _, end = grid_quantiles(p-step,a,grid_b,n)
            slope = grid_slope(y,nodes,start,end,step)
            if small.any():
                args = (y[small],nodes,p[small],a[small],grid_b[small],step[small])
                assert not np.any((start[small] < y[small,None]) & (end[small]>y[small,None]))
                slope[small] = small_step(*args)
                np.testing.assert_allclose(slope[small], small_step(*args,order=1),
                                           atol=1e-11, rtol=1e-10)
            assert np.all(slope[y==0] >= 0) and np.all(true[y==0] > 0)
            assert np.all(slope[p-step >= nodes[-1]] == 0)
            trials[str(n)] = slope
        trials["pair"] = np.where(take, trials["40"], trials["39"])
        result = record["local"][key] = {"capped_by_p":int(np.sum(step < cap))}
        for name, values in trials.items():
            local["grid"+name+"_"+key] = values
            result[name] = stats(true,values)
            top = np.where(take,40/41,39/40) if name=="pair" else int(name)/(int(name)+1)
            result[name]["flat"] = int(np.sum(p-step>=top))
        for name, mask in (("near",near),("other",~near)):
            result[name] = stats(true[mask],trials["39"][mask])
    local.to_csv(output/"delta_local.csv",index=False)
    (output/"delta.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n",encoding="utf8")
    return record


def emit(record, rev):
    ex, alt = record["example"]
    central = record["local"]["1e-05"]
    x, z = (record["fixed"][k]["origins"] for k in ("grid39","grid40"))
    print("series with an opposite sign or a tie on the grid",
          {k:(v["series"]["opposite"],v["series"]["grid_ties"]) for k,v in record["fixed"].items()})
    assert all(t["flat"]==t["grid_ties"] and t["integral_ties"]==0
               for case in record["local"].values() for t in (case["39"],case["40"],case["pair"]))
    values = {
        "gapNode":f"{ex['node']:.5f}", "gapRest":f"{ex['rest']:.5f}",
        "gapFirst":f"{float(ex['gap'])*1e10:.3f}", "gapSecond":f"{float(alt['gap'])*1e6:.3f}",
        "gapOrigins":record["rows"], "gapEligible":record["eligible"], "gapSeries":record["series"],
        "gapPositive":record["positive"], "gapChoice":record["choose40"],
        "gapSmall":record["small_p"], "gapLimited":central["capped_by_p"],
        "gapNear":central["near"]["n"], "gapOther":central["other"]["n"],
        "gapCut":f"{record['threshold']:.5f}",
        "gapNearError":f"{central['near']['p95']:.5f}", "gapOtherError":f"{central['other']['p95']:.5f}",
        "gapFlipA":x["opposite"], "gapFlipB":z["opposite"],
        "gapClearA":x["clear"], "gapClearB":z["clear"],
        "gapFlatA":x["both_all_zero"], "gapFlatB":z["both_all_zero"],
        "gapOpposite":central["39"]["opposite"], "gapTies":central["39"]["flat"],
    }
    def typeset(v):
        return f"{v:,}" if isinstance(v,int) else v
    lines = "".join("\\newcommand{\\"+k+"}{"+typeset(v)+"}\n" for k,v in values.items())
    for doc in ("artigo","suplemento"):
        (rev/doc).mkdir(exist_ok=True,parents=True)
        (rev/doc/"gap_values.tex").write_text(lines, encoding="ascii", newline="\n")
    for dest, caps in [("artigo/gaps.tex",(-5,)), ("suplemento/gap_steps.tex",(-6,-4))]:
        rows = []
        for exponent in caps:
            case = record["local"][f"1e{exponent:+03d}"]
            for grid in ("39","40","pair"):
                r = case[grid]
                prefix = "" if exponent == -5 else "$10^{"+str(exponent)+"}$ & "
                label = "Larger gap" if grid=="pair" else grid
                rows.append(prefix + label + f" & {r['median']:.6f} & {r['p95']:.6f}"
                            + f" & {r['opposite']} & {r['flat']}" + r" \\")
        (rev/dest).write_text("\n".join(rows)+"\n",encoding="ascii",newline="\n")


if __name__=="__main__":
    code, output = map(Path,sys.argv[1:])
    output.mkdir(parents=True,exist_ok=True)
    record = measure(code, output)
    if (code.parents[1]/"replica").is_dir() and output.resolve()==(code/"tables").resolve():
        emit(record,code.parents[1]/"replica")
