"""Boundary, sign and finite-step checks for the exploratory grid calculation."""
import json
from pathlib import Path

import numpy as np
from scipy.special import betaln, betainc

from exports.delta import (example, exact_slope, grid_quantiles, grid_slope,
                           interior_gap, loss, paired_loss, small_step)


def test_interior_nodes_and_example():
    p = np.array([.001,.125,.25,.375,.999])
    assert np.allclose(p+interior_gap(p,3), [.25,.25,.25,.25,.75])
    first, second = example()
    assert first["node"] < 0 < first["rest"] and second["node"] == 0
    assert round(first["total"],5)==-.48991 and round(second["total"],5)==.08385
    assert all(abs(r["node"]+r["rest"]-r["total"])<1e-15 for r in [first,second])


def test_slope_is_the_finite_change_in_crps():
    rng = np.random.default_rng(26801)
    p = rng.uniform(.05,.99,100)
    a,b = rng.uniform(1.01,12,(2,100))
    mu = a/(a+b)
    v = 2*np.exp(betaln(2*a,2*b)-2*betaln(a,b))/(a+b)
    y = rng.uniform(0,1,100)
    y[:40] = 0
    step = np.full_like(y,.001)
    dy = y*(2*betainc(a,b,y)-1)+mu*(1-2*betainc(a+1,b,y))
    def crps(r):
        return r*y+(1-r)*dy-r*(1-r)*mu-(1-r)**2*v
    computed = exact_slope(y,p,mu,a,b,v,step)
    np.testing.assert_allclose(computed,(crps(p-step)-crps(p))/step,rtol=0,atol=1e-12)
    assert np.all(computed[:40]>0)


def test_grid_differences_and_zero_slopes():
    y = np.array([0.,0.,.2,.6,.1,.9])
    p = np.array([.9,.21,.32,.1,.91,.3])
    a,b = np.full(6,2.),np.full(6,2.)
    s = np.full(6,.01)
    v,x = grid_quantiles(p,a,b,4)
    _,z = grid_quantiles(p-s,a,b,4)
    delta = loss(y,v,z)-loss(y,v,x)
    np.testing.assert_allclose(delta,paired_loss(y,v,z,x),atol=2e-16)
    np.testing.assert_allclose(grid_slope(y,v,x,z,s)*s,delta,atol=2e-16)
    assert delta[0]==delta[4]==0 and delta[1]>0


def test_nearly_zero_mass_under_analytic_positive_quantiles():
    p = np.array([1e-16,1e-10,1e-8])
    y = np.zeros_like(p)
    a,b = np.full_like(p,2),np.ones_like(p)
    v = np.arange(1,40)/40
    # At p=0 the positive quantile is sqrt(v). The speed is (1-v)/(2 sqrt(v)).
    limit = np.mean((1-v)**2/np.sqrt(v))
    np.testing.assert_allclose(small_step(y,v,p,a,b,p/2),limit,rtol=2e-7)


def test_experiments_without_missing_days_are_unchanged():
    """The imputation concerns the microbial series only. Energy and simulation keep their pins."""
    import hashlib
    root = Path(__file__).resolve().parents[1]
    baseline = json.loads((root/"verification/evidence/windows-level1.json").read_text(encoding="utf8"))
    hashes = baseline["maps"]["sha256_lf"]
    kept = [f"{part}/{name}.tex" for part,names in (
        ("artigo",("laws","energy_scores")),
        ("suplemento",("laws_control","energy_settings","years_full","ribeiro"))) for name in names]
    assert set(kept) <= set(hashes)
    for name in kept:
        pin = hashes[name]
        source = (root/"paper/reference"/name).read_text(encoding="utf8")
        # The pin predates three changes of layout made on 23 December to follow the template.
        source = source.replace(r"\botrule", r"\bottomrule").replace(
            r"[htbp]\centering" + "\n", r"[htbp]\centering\small" + "\n").replace(
            r"counts validation origins}", r"counts validation origins.}")
        if name == "artigo/energy_scores.tex":
            # The column of T_r was added on 30 December 2026.
            rows = [line.split(" & ") for line in source.splitlines()]
            source = "".join(" & ".join(r[:7]+r[8:])+"\n" for r in rows)
        assert hashlib.sha256(source.encode()).hexdigest()==pin
