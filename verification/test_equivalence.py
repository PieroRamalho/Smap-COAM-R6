"""Origin-level regression gate. A missing level 2 cache triggers real refits."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.drivers import TARGETS, configuration, prepare, run
from experiments.equivalence import RTOL, SCORE, compare


@pytest.fixture(scope="module")
def reference_code():
    from run_all import reference
    return reference()


@pytest.fixture(scope="module")
def refit(tmp_path_factory):
    from data.download import stage_inputs
    from run_all import latest

    configs = configuration()
    try:
        root = latest(2)
    except (FileNotFoundError, RuntimeError):
        root = None
    if root is not None:
        cached = Path(root) / "entrega/codigo"
        cfg = cached / "experiment-settings.json"
        if cfg.exists() and json.loads(cfg.read_text(encoding="utf8")) == configs:
            if all((cached / f"verification-{target}.json").is_file() for target in TARGETS):
                return cached, True
    work = tmp_path_factory.mktemp("paired") / "entrega/codigo"
    work.mkdir(parents=True)
    stage_inputs(work)
    prepare(work, configs, 1)
    return work, False


@pytest.mark.parametrize("target,expected", [("energy",2325),("simulation",702),("microbiome",1215)])
def test_origin_crps(refit, reference_code, target, expected):
    code, present = refit
    if not present:
        run(code, target, 2, 1, reference_code)
    checks = compare(code, reference_code, target, 2)
    assert all(r["rtol"] == RTOL == 1e-10 and r["atol"] == 0.0 for r in checks)
    assert sum(r["scores"] for r in checks) == expected
    # Identity is expected only on the machine that wrote the archive.
    assert all(r["agrees"] for r in checks), checks
    assert all(r["passed"] == (r["mismatches"] == 0 and r["different_targets"] == 0) for r in checks)


def test_agreement_rejects_a_changed_score(tmp_path, reference_code):
    """A change that could alter a printed value must not count as agreement."""
    import pandas as pd
    for name in ("experiment-settings.json", "simulation/test.csv"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "experiment-settings.json").write_text(json.dumps(configuration()), encoding="utf8")
    full = pd.read_csv(reference_code / "simulation/test.csv", float_precision="round_trip")
    part = full[(full.serie == "M") & (full.fold == 0) & (full.k == 7)].copy()
    part.to_csv(tmp_path / "simulation/test.csv", index=False)
    [clean] = compare(tmp_path, reference_code, "simulation", 2)
    assert clean["passed"] and clean["agrees"]
    part["BM_LOCAL"] += 2 * SCORE
    part.to_csv(tmp_path / "simulation/test.csv", index=False)
    [moved] = compare(tmp_path, reference_code, "simulation", 2)
    assert not moved["passed"] and not moved["agrees"]


def test_selection_settings():
    cfg = configuration()
    th = [i / 10 for i in range(21)] + [2.5, 3., 4., 5., 6., 8., 10.]
    assert all(x["theta"] == th and x["penalty"] == 25 for x in cfg.values())
    assert cfg["microbiome"]["tau"] == [1,2,3,5,7]
    assert cfg["energy"]["daily_tau"] == [1,7,15,30]
    assert cfg["energy"]["monthly_tau"] == [1,2,3]
    assert cfg["microbiome"]["max_E"] == cfg["energy"]["max_E"] == 20
    assert cfg["microbiome"]["sensitivity"]["logit_epsilon"] == 0.001
    assert cfg["simulation"]["panels"] == 32
