"""Export plotted quantities and descriptive summaries from the 18 December archive.

From this folder run python -B exportar.py. No model estimation, selection or plotting.
"""

from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dados"
OUT.mkdir(exist_ok=True)
SOURCE = ROOT.parents[1] / "entrega" / "codigo"
sys.path.insert(0, str(SOURCE))
for key in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
    os.environ[key] = "1"
import numpy as np
import pandas as pd
from scipy.special import betainc
from design import partition, get, mask, link, crps, delays
from impute import series
from energy import read_energy, cal
from study import TH, CFG

CORNERS = {"GLOBAL": "G", "TIME": "T", "LOCAL": "L", "TS": "J"}
ALL = list(CORNERS) + ["ANCHOR"]
KEY = "serie fold h k rep day y".split()
EXTERNAL = "PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM".split()
NAME = "SA_X_0002"
MICRO = SOURCE / "micro" / f"{NAME}_0_1_7"
ENERGY = SOURCE / "energy_v2"


def read(path):
    return pd.read_csv(SOURCE / path, float_precision="round_trip")


def save(name, records):
    df = pd.DataFrame(records)
    assert len(df)
    df.to_csv(OUT / (name + ".csv"), index=False, lineterminator="\n", encoding="utf8")
    print(name, len(df))


def check(a, b, eps=2e-12):
    np.testing.assert_allclose(a, b, atol=eps, rtol=2e-13)


def cube(prefix):
    return {
        letter + suffix: prefix + extra + "_" + part
        for part, letter in CORNERS.items()
        for suffix, extra in [("", ""), ("r", "M")]
    }


def model_cube():
    nodes = []
    for code in cube("Z"):
        nodes.append(
            {
                "procedure": code,
                "time": int(code[0] in "TJ"),
                "state": int(code[0] in "LJ"),
                "residual": int(code.endswith("r")),
                "microbial": cube("Z")[code],
                "energy": cube("B")[code],
            }
        )
    edges = []
    for a in nodes:
        for b in nodes:
            axes = ["time", "state", "residual"]
            change = [x for x in axes if a[x] != b[x]]
            if len(change) == 1 and a[change[0]]:
                p, q = a["procedure"], b["procedure"]
                edges.append(
                    dict(
                        first=p,
                        second=q,
                        axis=change[0],
                        in_original_table_3=int(
                            (p, q)
                            in {
                                ("T", "G"),
                                ("J", "T"),
                                ("Gr", "G"),
                                ("Lr", "L"),
                                ("Jr", "J"),
                                ("Jr", "Tr"),
                            }
                        ),
                    )
                )
    assert len(edges) == 12
    save("0_vertices", nodes)
    save("0_arestas", edges)
    return edges


def distance(x, q):
    d = np.linalg.norm((link(x) - link(q)) / np.maximum(link(x).std(0), 1e-4), axis=1)
    return d, d / max(1e-12, d.mean())


def fields(m):
    return dict(E=int(m.E), tau=int(m.tau), theta=m.theta, H=m.H if m.H else np.inf)


def weight_arrays(rel, age, theta, H):
    state = np.exp(-2 * theta * rel)
    time = np.exp2(-age / H) if H else np.ones_like(rel)
    both = state * time
    return state, time, both


def support_grid(case, rel, age, theta_values, half_lives, selected, unit):
    # D_i = 2 d_i / mean(d); all retained rows participate.
    D = 2 * rel
    settings = []
    for H in half_lives:
        theta = np.array(sorted(set(theta_values) | {p[0] for p in selected.values()}))
        logw = -theta[:, None] * D[None, :] - np.log(2.0) * age[None, :] / H
        w = np.exp(logw - logw.max(axis=1, keepdims=True))
        s = w.sum(1)
        s2 = (w * w).sum(1)
        m = s**2 / s2
        deriv = 2 * ((w * w @ D) / s2 - (w @ D) / s)
        if not np.isfinite(H):
            assert deriv.max() < 1e-11
            check(m[0], len(rel))
        if H in [1, 10, 12, 365, np.inf]:
            eps = 1e-5
            for j in [2, len(theta) // 2, -2]:

                def f(t):
                    v = np.exp(-t * D - np.log(2.0) * age / H)
                    return np.log(v.sum() ** 2 / (v @ v))

                check((f(theta[j] + eps) - f(theta[j] - eps)) / (2 * eps), deriv[j], 2e-7)
        for t, size, b in zip(theta, m, deriv):
            marks = []
            for code, (a, h, truth) in selected.items():
                if a == t and (h or np.inf) == H:
                    check(size, truth, 1e-8)
                    marks.append(code)
            settings.append(
                {
                    **case,
                    "theta": t,
                    "H": H,
                    "time_unit": unit,
                    "m": size,
                    "d_log_m_d_theta": b,
                    "n_library": len(rel),
                    "selected": "+".join(marks),
                }
            )
    assert sum(len(v["selected"].split("+")) for v in settings if v["selected"]) == len(selected)
    return settings


def example():
    y = series(NAME, 0, 7)[1]
    joint = read(MICRO / "choices.csv").set_index("model").loc["ZM_TS"]
    chosen = read(MICRO / "choices.csv").set_index("model")
    pred = np.load(MICRO / "forecast.npz")
    tests = read(MICRO / "test.csv")
    pair = read("folds.csv").query("serie==@NAME and h==1 and k==7 and fold==0").iloc[0]
    common = mask(y, 1, int(pair.E), int(pair.tau)) & mask(y, 1, int(pair.E2), int(pair.tau2))
    library, test = [p & common for p in partition(y, 0, 7)[-2:]]
    i = (tests.day - 55).abs().argmin()
    issue = int(tests.day.iloc[i])
    actual = tests.y.iloc[i]
    assert actual == y[0, issue]
    coordinates = issue - int(joint.tau) * np.arange(int(joint.E))
    day = np.arange(1, y.shape[1] + 1)
    save(
        "1_serie_alvo",
        dict(
            series=NAME,
            replicate=1,
            day=day,
            abundance=np.asarray(y)[0],
            delay_value=delays(y)[0],
            measured=np.isfinite(np.asarray(y)[0]).astype(int),
            available_at_issue=((day <= issue) & np.isfinite(np.asarray(y)[0])).astype(int),
            highlighted=np.isin(day, coordinates).astype(int),
            issue=int(issue) == day,
            target=day == issue + 1,
        ),
    )
    forecasts = []
    libraries = []
    coords = []
    cdf = {"z": np.linspace(0, 1, 1001)}
    selected = {}
    for letter, key in cube("Z").items():
        m = chosen.loc[key]
        e, tau = int(m.E), int(m.tau)
        X, v, r, t = get(y, 1, e, tau, library)
        query, obs, R, U = get(y, 1, e, tau, test)
        assert U[i] + 1 == issue and R[i] == 0 and obs[i] == actual
        d, rel = distance(X, query[i])
        age = np.abs(t + 1 - issue)
        state, time, both = weight_arrays(rel, age, m.theta, m.H)
        size = both.sum() ** 2 / (both @ both)
        check(size, pred[key + "_m"][i], 1e-8)
        assert len(X) == library.sum()
        pi, mu, phi = [pred[key + "_" + k][i] for k in ("p", "mu", "phi")]
        score = tests[key].iloc[i]
        check(score, crps(actual, mu, phi, pi))
        forecasts.append(
            dict(
                model=letter,
                source=key,
                issue_day=issue,
                target_day=issue + 1,
                observed=actual,
                original_panel_D=int(letter in ["G", "J", "Jr"]),
                **fields(m),
                m=size,
                pi=pi,
                mu=mu,
                phi=phi,
                mean=(1 - pi) * mu,
                crps=score,
                positive_fallback=int(pred[key + "_short"][i]),
            )
        )
        cdf[letter] = pi + (1 - pi) * betainc(mu * phi, (1 - mu) * phi, cdf["z"])
        coords.extend(
            dict(
                model=letter,
                coordinate=j + 1,
                day=issue - j * tau,
                abundance=query[i, j],
                logit=link(query[i, j]),
                standardised_logit=(link(query[i, j]) - link(X).mean(0)[j])
                / max(link(X).std(0)[j], 1e-4),
            )
            for j in range(e)
        )
        lib = pd.DataFrame(
            dict(
                model=letter,
                replicate=r + 1,
                day=t + 1,
                age_days=age,
                distance=d,
                relative_distance=rel,
                state=state,
                time=time,
                both=both,
                share=both / both.sum(),
                likelihood_weight=both * size / both.sum(),
                target_day=t + 2,
                target=v,
            )
        )
        for j in range(e):
            lib["x" + str(j + 1)] = X[:, j]
        libraries.append(lib)
        if letter in ("J", "Jr"):
            selected[letter] = (m.theta, m.H, size)
            assert e == 3 and tau == 2
            rel_ref, age_ref = rel, age
    lib = pd.concat(libraries, ignore_index=True)
    save("1_biblioteca", lib)
    groups = lib[lib.model == "Jr"]
    weights = {"day": day}
    for key in ("state", "time", "both"):
        vals = groups[key].to_numpy()
        weights[key + "_pct"] = (
            100 * np.bincount(groups.day, weights=vals, minlength=111)[1:] / vals.sum()
        )
        check(weights[key + "_pct"].sum(), 100)
    save("1_pesos_diarios_Jr", weights)
    save("1_consulta", coords)
    save("1_previsoes", forecasts)
    save("1_cdf", cdf)
    grid = support_grid(
        dict(series=NAME, replicate=1, issue_day=issue, E=3, tau=2),
        rel_ref,
        age_ref,
        np.arange(201) / 20,
        [*range(1, 111), np.inf],
        selected,
        "day",
    )
    save("1_m_theta_H", grid)


def se(x):
    return np.std(x, ddof=1) / np.sqrt(len(x))


def simulation():
    trials = read("simulation/test.csv")
    assert trials.h.eq(1).all()
    names = [k + "_" + v for k in ["B", "Z", "BM", "ZM"] for v in ALL] + [
        "SELECT",
        "oracle",
        "SMAP",
        "linear",
    ]
    panel = trials.groupby(["serie", "k", "fold"])[names].mean()
    assert len(panel) == 288 and trials.groupby(["serie", "k", "fold"]).size().eq(54).all()
    counts = trials.groupby(["serie", "k", "fold"])[names].count()
    assert counts.isin([0, 54]).all().all()
    full = panel.rename_axis(index=["law", "k", "panel"]).reset_index()
    full["n"] = 54
    save("2_paineis", full)
    active = []
    stats = []
    pairs = []
    means = []
    for (law, k), rows in full.groupby(["law", "k"]):
        assert len(rows) == 32
        oracle = rows.oracle
        mapping = cube("B" if law == "M" else "Z")
        for proc in names:
            col = rows[proc]
            if col.isna().all():
                continue
            assert col.notna().all()
            delta = col - oracle
            stats.append(
                dict(
                    law=law,
                    k=k,
                    model=proc,
                    n_panels=len(rows),
                    mean_crps=col.mean(),
                    se_crps=se(col),
                    mean_oracle=oracle.mean(),
                    excess_pct=100 * (col.mean() / oracle.mean() - 1),
                    difference=delta.mean(),
                    se_difference=se(delta),
                )
            )
        if k != 7:
            continue
        scores = rows[["law", "panel", "oracle", *mapping.values()]].rename(
            columns={v: k for k, v in mapping.items()}
        )
        active.append(scores)
        for local in ["L", "Lr"]:
            x = 100 * (scores[local] / scores.G - 1)
            y = 100 * (scores[local] / scores.Gr - 1)
            case = pd.DataFrame(
                dict(
                    law=law,
                    panel=scores.panel,
                    local=local,
                    x_vs_G_pct=x,
                    y_vs_Gr_pct=y,
                    upper_left=((x < 0) & (y > 0)).astype(int),
                )
            )
            pairs.append(case)
            for base, values in [("G", x), ("Gr", y)]:
                d = scores[local] - scores[base]
                means.append(
                    dict(
                        law=law,
                        local=local,
                        reference=base,
                        n_panels=32,
                        mean_panel_pct=values.mean(),
                        se_panel_pct=se(values),
                        change_of_means_pct=100 * (scores[local].mean() / scores[base].mean() - 1),
                        mean_paired_difference=d.mean(),
                        se_paired_difference=se(d),
                    )
                )
    stats = pd.DataFrame(stats)
    original = read("tables/simulation.csv")
    merged = original.merge(stats, on=["law", "k", "model"], validate="1:1")
    assert len(merged) == len(original)
    for a, b in [
        ("crps", "mean_crps"),
        ("oracle", "mean_oracle"),
        ("excess", "excess_pct"),
        ("se", "se_difference"),
    ]:
        check(merged[a], merged[b])
    save("2_cubo_k7", pd.concat(active))
    save("2_resumo", stats)
    save("2_coordenadas", pd.concat(pairs))
    save("2_medias_ep", means)


def microbiome(edges):
    a = read("micro/test.csv").query("k==7")
    b = read("comparadores/results/scores.csv")
    free = read("tables/unpenalised.csv")
    assert len(a) == len(b) == len(free)
    d = a.merge(b[KEY + EXTERNAL], on=KEY, validate="1:1").merge(
        free[KEY + ["SELECT", "FREE"]], on=KEY + ["SELECT"], validate="1:1"
    )
    assert len(d) == len(a)
    assert d.groupby("h").size().index.tolist() == [1, 3, 7]
    models = [k + "_" + v for k in ("B", "Z", "ZM") for v in ALL] + ["SELECT", "FREE"] + EXTERNAL
    assert len(models) == 28 and d[models].notna().all().all()
    groups = d.groupby(["h", "serie"])
    by_series = groups[models].mean()
    by_series.insert(0, "n", groups.size())
    assert len(by_series) == 135
    export = by_series.rename_axis(index=["days", "series"]).reset_index()
    save("3_crps_series", export)
    save(
        "3_crps_longo",
        export.melt(id_vars=["days", "series", "n"], var_name="model", value_name="mean_crps"),
    )
    contrasts = {
        ("SMAP", "SMAPLIN"): "state",
        ("Z_GLOBAL", "SMAPLIN"): "other",
        ("Z_LOCAL", "ZM_GLOBAL"): "other",
        ("ZM_LOCAL", "ZM_GLOBAL"): "state",
        ("ZM_TS", "SMAP"): "other",
        ("Z_TS", "SMAP"): "other",
    }
    for v in edges:
        contrasts[cube("Z")[v["first"]], cube("Z")[v["second"]]] = v["axis"]
    for ref in EXTERNAL + ["Z_TS", "ZM_TS"]:
        contrasts["FREE", ref] = "family_search"
    figure = [
        ("SMAP", "SMAPLIN"),
        ("Z_TIME", "Z_GLOBAL"),
        ("Z_TS", "Z_TIME"),
        ("ZM_GLOBAL", "Z_GLOBAL"),
        ("ZM_TS", "Z_TS"),
        ("ZM_TS", "ZM_TIME"),
        ("ZM_TS", "SMAP"),
    ]
    letters = {v: k for k, v in cube("Z").items()}
    rows = []
    ref = read("tables/contrasts.csv").query('k==7 and sub=="all"').set_index(["h", "first", "second"])
    baseline = read("tables/free_comparisons.csv").set_index(["h", "method"])
    for h, g in by_series.groupby(level="h"):
        for (p, q), axis in contrasts.items():
            change = 100 * (g[p] / g[q] - 1)
            win, tie, loss = [int(v.sum()) for v in (change < 0, change == 0, change > 0)]
            assert len(change) == win + tie + loss == 45
            lo, med, hi = np.quantile(change, [0.25, 0.5, 0.75])
            if (h, p, q) in ref.index:
                old = ref.loc[h, p, q]
                check([med, win, tie, loss], [old.pct, old.win, old.tie, old.loss])
            if p == "FREE":
                old = baseline.loc[h, q]
                check([med, win, tie], [old.pct, old.wins, old.ties])
            rows.append(
                dict(
                    days=h,
                    original_row=figure.index((p, q)) + 1 if (p, q) in figure else None,
                    axis=axis,
                    first=p,
                    second=q,
                    first_display=letters.get(p, p),
                    second_display=letters.get(q, q),
                    n_series=len(change),
                    q25=lo,
                    median_pct=med,
                    q75=hi,
                    W=win,
                    ties=tie,
                    losses=loss,
                )
            )
    save("3_contrastes", rows)


def energy():
    test = read(ENERGY / "test.csv").sort_values(["h", "issue"])
    chosen = read(ENERGY / "choices.csv")
    annual = read("ribeiro/forecasts.csv")
    assert test.groupby("h").size().to_dict() == {1: 93, 7: 405, 30: 401, 60: 397}
    monthly = test[test.h == 1][["date", "issue", "y"]].copy()
    monthly["month"] = monthly.date.str[:7]
    annual = annual.merge(monthly, on="month", validate="m:1", suffixes=("", "_direct"))
    check(annual.y, annual.y_direct)
    assert len(annual) == 558 and not annual.duplicated(["month", "family", "q"]).any()
    annual["procedure"] = annual.family + "_2" + annual.q.astype(str)
    annual["location"] = np.where(annual.family == "BARMA", "mean", "median")
    annual["p"] = 2
    annual["crps_pp"] = annual.crps * 100
    save(
        "4_sazonais",
        annual[
            [
                "issue",
                "date",
                "y",
                "procedure",
                "family",
                "p",
                "q",
                "location",
                "mu",
                "shape",
                "crps",
                "crps_pp",
            ]
        ],
    )
    table = read("ribeiro/means.csv").set_index(["family", "q"])
    for pair, g in annual.groupby(["family", "q"]):
        check(g.crps.mean(), table.loc[pair, "mean_crps"])
    labels = [f"{k}_{v}" for k in ("B", "BM") for v in ALL] + ["classical", "linear", "persistence"]
    scores = test[["serie", "h", "issue", "date", "y", *labels]].rename(columns={"serie": "frequency"})
    scores.insert(2, "unit", np.where(scores.h == 1, "month", "day"))
    sea = annual.pivot(index="date", columns="procedure", values="crps")
    add = list(sea.columns)
    scores = scores.merge(sea, on="date", how="left", validate="m:1")
    scores.loc[scores.frequency != "monthly", add] = np.nan
    recursive = []
    for suff, flag in [("", "selected"), ("_fixed", "fixed")]:
        ex = read(ENERGY / "monthly_1" / ("recursive" + suff + ".csv"))
        ex = ex.merge(monthly[["date", "issue", "y"]], on=["date", "y"], validate="1:1")
        assert len(ex) == 93
        ex["setting"] = flag
        recursive.append(
            ex[
                [
                    "setting",
                    "issue",
                    "date",
                    "y",
                    "theta",
                    "A",
                    "frozen",
                    "frozen_mu",
                    "frozen_phi",
                    "D",
                    "D_mu",
                    "D_phi",
                ]
            ]
        )
    save("4_recursao", pd.concat(recursive))
    save("4_crps_origens", scores)
    reference = read("tables/energy.csv").set_index("h")
    rows = []
    letters = {v: k for k, v in cube("B").items()}
    for h, part in scores.groupby("h"):
        G = part.B_GLOBAL.mean()
        unit = part.unit.iloc[0]
        for name in labels + (add if h == 1 else []):
            assert part[name].notna().all()
            avg = part[name].mean()
            if name in labels:
                check(avg, reference.loc[h, name])
            rows.append(
                dict(
                    h=h,
                    unit=unit,
                    procedure=name,
                    display=letters.get(name, name),
                    n=len(part),
                    mean_crps=avg,
                    mean_crps_pp=100 * avg,
                    change_vs_G_pct=100 * (avg / G - 1),
                )
            )
    save("4_resumo", rows)
    choices = chosen[["serie", "h", "model", "E", "tau", "theta", "H", "lam", "val", "m"]].copy()
    choices["H"] = choices["H"].replace(0.0, np.inf)
    save("4_escolhas", choices)
    grid = []
    candidates = []
    screen = []
    for h, part in test.groupby("h"):
        is_month = h == 1
        unit = "month" if is_month else "day"
        energy_case = part.serie.iloc[0]
        folder = ENERGY / f"{energy_case}_{h}"
        dates, y = read_energy(is_month)
        tr, va, lib, query = cal(dates, h, is_month)
        shortlist = read(folder / "screen.csv")
        for rec in shortlist[shortlist.finalist == 1].itertuples():
            valid = mask(y, h, int(rec.E), int(rec.tau))
            lib &= valid
            query &= valid
        m = chosen[(chosen.h == h) & (chosen.model == "B_TS")].iloc[0]
        e, tau = int(m.E), int(m.tau)
        x, _, _, t = get(y, h, e, tau, lib)
        q, z, _, u = get(y, h, e, tau, query)
        check(z, part.y)
        assert int(u[0] + 1) == int(part.day.iloc[0])
        rel = distance(x, q[0])[1]
        age = abs(t - u[0])
        size = np.load(folder / "forecast.npz")["B_TS_m"][0]
        cfg = {"h": h, "issue": part.issue.iloc[0], "E": e, "tau": tau}
        grid.extend(
            support_grid(
                cfg, rel, age, TH, [v or np.inf for v in reversed(CFG["monthly_half_lives" if is_month else "daily_half_lives"])], {"J": (m.theta, m.H, size)}, unit
            )
        )
        v = read(folder / "validation.csv")
        v["H"] = v["H"].replace(0.0, np.inf)
        v["unit"] = unit
        v["h"] = h
        candidates.append(v)
        screen.extend(
            dict(unit=unit, h=h, theta=t, H=H) for H in [v or np.inf for v in reversed(CFG["monthly_half_lives" if is_month else "daily_half_lives"])] for t in TH
        )
    save("4_grade_triagem", screen)
    save("4_validacao", pd.concat(candidates))
    save("4_m_theta_H", grid)


def main():
    if os.environ.get("SMAP_EXPERIMENT") == "energy":
        energy()
        return
    edges = model_cube()
    example()
    simulation()
    microbiome(edges)
    # Import the energy configuration in a fresh interpreter.
    import subprocess
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve())],
                   env=dict(os.environ, SMAP_EXPERIMENT="energy"), check=True)
    print("OK")


if __name__ == "__main__":
    main()
