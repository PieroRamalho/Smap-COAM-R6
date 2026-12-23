"""Imputed delays and the control with presence indicators."""
from pathlib import Path
import sys

import numpy as np
import pytest
from scipy.special import betainc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.smaplocal import design, engine, impute

CASES = [("SA_X_0002", 0), ("WC_X_0063", 5)]


@pytest.fixture(scope="module", params=CASES, ids=lambda c: f"{c[0]}-{c[1]}")
def case(request):
    name, fold = request.param
    y = design.data()[name]
    return y, design.partition(y, fold, 7), impute.series(name, fold, 7), fold


def test_observed_values_origins_and_targets_are_kept(case):
    y, parts, stages, _ = case
    seen = np.isfinite(y)
    assert (~seen).any()
    for z in stages:
        np.testing.assert_array_equal(np.asarray(z), y)
        np.testing.assert_array_equal(z.fill[seen], y[seen])
        added = z.fill[~seen & np.isfinite(z.fill)]
        assert added.size and (added >= 0).all() and (added < 1).all()
        for h, e, tau in ((1, 1, 1), (3, 7, 1), (7, 4, 3)):
            r, t = np.nonzero(design.mask(z, h, e, tau))
            assert seen[r, t].all() and seen[r, t+h].all()
            x, v, *_ = design.get(z, h, e, tau, design.mask(z, h, e, tau))
            assert np.isfinite(x).all() and np.isfinite(v).all()


def test_test_replicate_and_future_do_not_enter(case):
    y, parts, _, fold = case
    library = np.broadcast_to(parts[2], y.shape)
    base = impute.recursion(y, library)
    cut = 60
    altered = y.copy()
    late = np.isfinite(y[fold]) & (np.arange(y.shape[1]) > cut)
    altered[fold, late] = .5*altered[fold, late] + .2
    again = impute.recursion(altered, library)
    others = np.arange(len(y)) != fold
    np.testing.assert_array_equal(again[others], base[others])
    np.testing.assert_array_equal(again[fold, :cut+1], base[fold, :cut+1])


def test_filled_value_is_the_predictive_median(case):
    y, parts, _, _ = case
    train = np.broadcast_to(parts[2], y.shape)
    z = impute.recursion(y, train)
    ok = design.mask(y, 1, 2, 1) & train
    f = engine.Fit(y, 1, 2, 1, ok, ok, True, True)
    x = design.link(design.get(y, 1, 2, 1, ok)[0])
    m, s = x.mean(0), np.maximum(x.std(0), 1e-4)
    phi = np.exp(f.b[-1])
    checked = 0
    for r, t in zip(*np.nonzero(~np.isfinite(y))):
        # A gap after two missing or restarted days has no past error.
        if t < 3 or not np.isfinite(z[r, t-2:t]).all() or y[r, t-1] != 0:
            continue
        v = np.r_[1., (design.link(z[r, [t-1, t-2]])-m)/s]
        p, mu = 1/(1+np.exp(-v@f.a)), 1/(1+np.exp(-v@f.b[:3]))
        if p >= .5:
            assert z[r, t] == 0
        else:
            assert p+(1-p)*betainc(mu*phi, (1-mu)*phi, z[r, t]) == pytest.approx(.5, abs=1e-8)
        checked += 1
    assert checked


def test_no_imputation_returns_the_measured_data(monkeypatch):
    monkeypatch.setitem(impute.CFG, "imputation", "none")
    a, b = impute.series(*CASES[0], 7)
    assert a is b and a is design.data()[CASES[0][0]]


def test_presence_indicators_remove_the_arbitrary_zero(monkeypatch):
    """With one indicator per delay the global fit no longer depends on epsilon.

    The series has zeros and no value near one, where the upper bound also acts.
    """
    name, fold = "SA_X_0017", 5
    y, z = design.data()[name], impute.series(name, fold, 7)[1]
    positive = z.fill[np.isfinite(z.fill) & (z.fill > 0)]
    assert (y == 0).any() and 1e-4 < positive.min() and positive.max() < .999
    ok, parts = design.mask(z, 1, 2, 1), design.partition(y, fold, 7)

    def change(presence):
        loss = []
        for eps in (1e-5, 1e-4):
            monkeypatch.setattr(design, "EPS", eps)
            f = engine.Fit(z, 1, 2, 1, ok & parts[2], ok & parts[3], True, True, presence=presence)
            assert f.presence is presence and f.success
            loss.append(f.predict(0, 0, 0)["loss"])
        return np.abs(loss[0]-loss[1]).max()

    assert change(True) < 1e-5 < 1e-4 < change(False)
