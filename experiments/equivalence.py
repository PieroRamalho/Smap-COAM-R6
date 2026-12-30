"""Compare individual CRPS, paired by recorded origin and model, before aggregation."""
from pathlib import Path
import json

RTOL = 1e-10
# Refits on another operating system or library build are not identical. They agree with
# the archive when at most SHARE of the scores move by more than SCORE and no model mean
# by more than MEAN, half of the last digit printed for a mean score. A few folds with
# long delay vectors have a nearly flat likelihood, and the optimiser stops elsewhere.
SCORE, SHARE, MEAN = 2e-5, 2e-3, 5e-6
ORIGIN = ["serie", "fold", "h", "k", "rep", "day"]
BASELINES = "PERS CLIM BAR LNAR ZIBAR SMAP SMAPLIN GP GPT CLV GBM".split()


def methods(*families):
    return [f"{family}_{mode}" for family in families
            for mode in ("GLOBAL", "TIME", "LOCAL", "TS", "ANCHOR")]


def cases(target, level, config):
    if target == "energy":
        subset = {"serie": "monthly", "h": 1} if level == 2 else {}
        yield ("energy_v2/test.csv", ORIGIN + ["issue", "date"],
               methods("B", "BM") + ["classical", "linear", "persistence"], subset)
        for label in ("recursive", "recursive_fixed"):
            yield f"energy_v2/monthly_1/{label}.csv", ["date"], ["A", "frozen", "D"], {}
        yield "ribeiro/forecasts.csv", ["month", "family", "q"], ["crps"], {}
        if level == 3:
            for a,b in config["validation_windows"]:
                for h in config["daily_horizons"]:
                    path = f"../../replica/energia/runs/{a}_{b}_{h}/test.csv"
                    yield path, ORIGIN + ["issue","date"], methods("B","BM"), {}
    elif target == "microbiome":
        sub = config["level2"]
        subset = {"serie": sub["series"], "fold": sub["fold"], "h": sub["horizon"],
                  "k": 7} if level == 2 else {}
        yield "micro/test.csv", ORIGIN, methods("B", "Z", "ZM") + ["SELECT"], subset
        yield "comparadores/results/scores.csv", ORIGIN + ["E","tau"], BASELINES, subset
        if level == 3:
            yield "short_check/test.csv", ORIGIN, methods("B"), {}
            for rule in ("last", "none"):
                yield rule+"_scores.csv", ORIGIN, ["Z_GLOBAL","Z_TIME","Z_TS","ZM_GLOBAL","ZM_TIME","ZM_TS"], {}
            origin = ["serie","fold","rep","day"]
            bridge = "../../replica/ponte/"
            for trial in ("tau", "legacy", "clip", "eps", "ma", "presence", "presence_ma",
                          "presence_eps", "presence_eps_ma"):
                yield bridge + trial + "_pred.csv", origin, ["J","T","G"], {}
            for h in (3, 7):
                for trial in ("eps", "ma", "presence", "presence_ma"):
                    yield bridge + f"h{h}_{trial}_pred.csv", origin, ["J","T","G"], {}
            yield bridge + "time_pred.csv", origin, ["T"], {}
            yield bridge + "eps_grid.csv", origin, ["J","T"], {}
    elif target == "simulation":
        sub = config["level2"]
        subset = {"serie": sub["law"], "fold": sub["panel"], "h": 1,
                  "k": sub["library_size"]} if level == 2 else {}
        if level == 3:
            models = methods("B","BM","Z","ZM") + ["SELECT"]
        elif sub["law"] == "M":
            models = methods("B","BM")
        else:
            models = methods("B","Z") + ["SELECT"]
            if sub["library_size"] == 7:
                models += methods("ZM")
        yield "simulation/test.csv", ORIGIN, models + ["oracle", "SMAP", "linear"], subset
        if level == 3:
            yield "simulation_bounded/test.csv", ORIGIN, methods("B","Z","ZM") + ["SELECT", "oracle"], {}
            yield "floor_scores.csv", ["law", "panel", "limit", "procedure"], ["crps"], {}
    else:
        raise ValueError(target)


def compare(code, reference, target, level):
    import numpy as np
    import pandas as pd

    code, reference = Path(code), Path(reference)
    configs = json.loads((code / "experiment-settings.json").read_text(encoding="utf8"))
    metrics = []
    for path, key, columns, subset in cases(target, level, configs[target]):
        def read(root, filters):
            f = pd.read_csv(root / path, float_precision="round_trip")
            for field, value in filters.items():
                f = f.loc[f[field] == value]
            paired = f.set_index(key).sort_index()
            if not paired.index.is_unique:
                raise AssertionError(f"{path}: duplicate origin keys")
            return paired
        observed, expected = read(code, {}), read(reference, subset)
        if expected.empty or not observed.index.equals(expected.index):
            raise AssertionError(f"{path}: origin keys differ (got {len(observed)}, expected {len(expected)})")
        target_a, target_b = observed.y.to_numpy(float), expected.y.to_numpy(float)
        if not np.isfinite(target_a).all() or not np.isfinite(target_b).all():
            raise AssertionError(f"{path}: non-finite targets")
        # A difference in y is still a hard failure. Collect score diagnostics
        # as well, so a platform mismatch can be investigated from one run.
        target_mismatches = int((target_a != target_b).sum())
        a = observed[columns].to_numpy(float)
        b = expected[columns].to_numpy(float)
        # The smaller libraries and law M have structural missing model columns.
        if not np.array_equal(np.isnan(a), np.isnan(b)):
            raise AssertionError(f"{path}: missing scores do not match")
        active = ~np.isnan(b)
        if not active.any(axis=1).all() or not np.isfinite(a[active]).all() or not np.isfinite(b[active]).all():
            raise AssertionError(f"{path}: non-finite or missing scores")
        absdiff = np.where(active, np.abs(a - b), 0.)
        ratio = np.divide(absdiff, np.abs(b), out=np.zeros_like(b), where=active & (b != 0))
        fail = active & (absdiff > RTOL * np.abs(b))
        zero = (b == 0) & fail
        drift = np.abs(np.where(active, a - b, 0.).sum(axis=0) / np.maximum(1, active.sum(axis=0)))
        i, j = np.unravel_index((zero if zero.any() else ratio).argmax(), ratio.shape)
        metrics.append(dict(path=path, rows=len(observed), models=columns, scores=int(active.sum()),
                            max_absolute=float(absdiff.max()), rtol=RTOL, atol=0.,
                            max_relative=None if zero.any() else float(ratio.max()),
                            zero_mismatches=int(zero.sum()), mismatches=int(fail.sum()),
                            worst_key=str(observed.index[i]), worst_model=columns[j],
                            different_targets=target_mismatches,
                            max_target_delta=float(np.max(np.abs(target_a-target_b))),
                            max_mean_shift=float(drift.max()),
                            passed=not bool(fail.any()) and not target_mismatches,
                            moved=int((absdiff > SCORE).sum()),
                            agrees=bool((absdiff > SCORE).sum() <= SHARE * active.sum() and drift.max() <= MEAN
                                        and np.max(np.abs(target_a - target_b)) <= 1e-12)))
    return metrics
