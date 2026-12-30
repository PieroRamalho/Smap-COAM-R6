"""Statements added after the review of 30 December 2026."""
from pathlib import Path
import csv
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verification.test_numbers import staged  # noqa: F401


def diagnostics(staged, name):
    return pd.read_csv(staged / "replica/diagnosticos" / name)


def text(name):
    return " ".join((ROOT / "paper" / name).read_text(encoding="utf8").split())


def chosen(measured):
    """Apply the rule of Supplement S5 to the released tables."""
    names = []
    above = 0
    limits = dict(A=.3, B=.5, C=.7)
    with (ROOT / "data/processed/series_info.csv").open(encoding="utf8", newline="") as f:
        listed = {r["serie"]: r["conjunto"] for r in csv.DictReader(f)}
    with ZipFile(ROOT / "data/processed/inputs.zip") as z:
        for t in ("SA", "SB", "SC", "WA", "WB", "WC"):
            table = pd.read_csv(z.open(f"abundance_{t}.csv")).filter(regex="^X_")
            assert len(table) == 880
            zero = (table == 0).sum()
            share = zero / (table.notna().sum() if measured else 880)
            order = table.mean().sort_values(ascending=False).index
            used = []
            for label, limit in limits.items():
                top = [a for a in order if share[a] <= limit and a not in used][:3]
                used += top
                names += [(f"{t}_{a}", label) for a in top]
            finite = zero / table.notna().sum()
            above += sum(finite[s[3:]] > limits[c] for s, c in listed.items() if s.startswith(t))
    return dict(names), listed, above


def test_rule_that_selected_the_series():
    scheduled, listed, above = chosen(measured=False)
    assert scheduled == listed and len(listed) == 45
    assert [list(listed.values()).count(c) for c in "ABC"] == [15, 12, 18]
    other, _, _ = chosen(measured=True)
    assert (above, len(other), len(set(other) & set(listed))) == (12, 39, 37)
    s = text("suplemento/protocol.tex")
    assert "This gave 15, 12 and 18 series" in s and "have selected 39 series, 37 of them in common" in s


def test_simulation_statements(staged):
    d = diagnostics(staged, "simulation_pairs.csv").set_index(["design", "law", "first", "second"])
    main = d.loc["simulation"]
    for law in ("S", "TS"):
        assert abs(main.loc[(law, "L", "G"), "mean"]) < main.loc[(law, "L", "G"), "se"]
    v = main.loc[("T", "Gr", "G")]
    assert v["mean"] < -2 * v.se


def test_energy_statements(staged):
    d = diagnostics(staged, "energy_ranges.csv").set_index(["h", "first", "second"])
    families = {k: d.loc[(1, k + " (2,1)", k + " (2,0)")] for k in ("BARMA", "KARMA", "UBXII")}
    assert all(v.change < 0 for v in families.values())
    assert [k for k, v in families.items() if v.hi < 0] == ["UBXII"]
    assert d.loc[(1, "BARMA (2,1)", "B_LOCAL"), "hi"] < 0
    # The article names the comparators, because the lowest test mean is not a validation choice.
    classical = d.loc[(1, "BARMA (2,1)", "classical")]
    assert classical.change < 0 < classical.hi
    month = pd.read_csv(staged / "entrega/codigo/energy_v2/monthly_1/test.csv")[["B_LOCAL", "B_TS", "BM_LOCAL", "BM_TS", "classical"]].mean()
    assert month.min() == month.B_LOCAL == month.B_TS
    assert d.loc[(7, "B_LOCAL", "B_GLOBAL"), "lo"] > 0
    assert d.loc[(30, "B_LOCAL", "B_GLOBAL"), "hi"] < 0 and d.loc[(60, "B_LOCAL", "B_GLOBAL"), "hi"] < 0
    assert d.loc[(60, "BM_TS", "BM_TIME"), "change"] == 0


def test_statements_without_imputation(staged):
    d = diagnostics(staged, "measured.csv").set_index(["h", "first", "second", "delays"])
    for h in (1, 3):
        assert d.loc[(h, "Jr", "Tr", "measured"), "median"] < d.loc[(h, "Jr", "Tr", "imputed"), "median"] < 0
    one = d.loc[(1, "Gr", "G", "measured")]
    assert one.lo < 0 < one.hi
    for h in (1, 3, 7):
        change = d.loc[(h, "Jr", "Jr", "imputed vs measured")]
        assert change.lo < 0 < change.hi
    choices = pd.read_csv(staged / "entrega/codigo/none_choices.csv")
    assert choices.E.max() == 5 and (choices.testopt == 1).all() and (choices.validopt == 1).all()
    assert "the selected dimension did not exceed five" in text("artigo/microbiology.tex")


def test_the_limit_of_the_likelihood(staged):
    """The refit with the original limit reproduces the archive, and the text holds without it."""
    z = pd.read_csv(staged / "entrega/codigo/floor_scores.csv")
    main = pd.read_csv(staged / "entrega/codigo/simulation/test.csv").query("k == 7")
    modes = dict(G="GLOBAL", T="TIME", L="LOCAL", J="TS")
    mean = main.groupby("serie").mean(numeric_only=True)
    e = z.groupby(["limit", "law", "procedure"]).crps.mean()
    old, new = z.limit.max(), z.limit.min()
    for law in ("G", "T", "S", "TS", "M"):
        for name, mode in modes.items():
            for r in ("", "r"):
                column = f"{'B' if law == 'M' else 'Z'}{'M' if r else ''}_{mode}"
                # Platforms differ in the last digits of the optimiser.
                assert e[old, law, name + r] == pytest.approx(mean.loc[law, column], rel=2e-3)
        assert e[new, law, "G"] < e[old, law, "G"] and e[new, law, "Gr"] < e[old, law, "Gr"]
    assert e[old, "S", "L"] < e[old, "S", "G"] and e[new, "S", "L"] > e[new, "S", "G"]
    micro = pd.read_csv(staged / "entrega/codigo/micro/test.csv").query("h == 1 and k == 7").y
    assert micro[micro > 0].min() > 1e-5


def test_coverage_statements(staged):
    d = diagnostics(staged, "coverage.csv").groupby(["model", "h"]).median(numeric_only=True)
    assert (d["mass"] > 90).all() and (d.gap < 0).all()
    assert all(d.loc[("Free", h), "gap"] < d.loc[("Local", h), "gap"] for h in (1, 3, 7))


def test_the_energy_blocks_resample_whole_years():
    sys.path.insert(0, str(ROOT / "exports"))
    source = (ROOT / "exports/precision.py").read_text(encoding="utf8")
    assert "12 if h==1 else 52" in source
    # The resampling of a constant ratio has no spread.
    space = {"np": np}
    start = source.index("def blocks(")
    exec(source[start:source.index("def energy(")], space)
    a = np.linspace(1, 2, 60)
    assert space["blocks"](a, 2 * a, 12, 50, 1) == pytest.approx((-50, -50, -50))
