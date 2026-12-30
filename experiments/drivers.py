"""Isolated drivers. Numerical code is copied into a run, never imported from results."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
METHOD = ROOT / "src" / "smaplocal"
TARGETS = ("energy", "simulation", "microbiome")
THREADS = ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")


def configuration():
    return {name: yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text(encoding="utf8"))
            for name in TARGETS}


def validate(configs):
    for name in TARGETS:
        cfg = configs[name]
        th = cfg["theta"]
        if len(th) < 2 or sorted(set(th)) != th or th[0] != 0:
            raise ValueError(f"{name}: theta must increase strictly from zero")
        for key, grid in cfg.items():
            if key.endswith("half_lives"):
                if len(grid) < 2 or grid[0] != 0 or any(h <= 0 for h in grid[1:]):
                    raise ValueError(f"{name}: start {key} with 0, then positive values")
            if key.endswith("tau") and isinstance(grid, list):
                if 1 not in grid or min(grid) < 1:
                    raise ValueError(f"{name}: {key} requires positive lags including 1")
        if cfg["penalty"] <= 0 or cfg.get("max_E", 1) < 1:
            raise ValueError("Use positive penalty and embedding bound")
        for key in ("logit_epsilon", "positive_epsilon"):
            if not 0 < cfg[key] < 0.5:
                raise ValueError(f"Invalid {key}")


def prepare(code_dir, configs=None, nproc=1):
    """Populate work/entrega/codigo and work/replica from source files only.

    Use a separate work directory for every new configuration or input hash.
    No prior fit is copied from the reference tree.
    """
    code = Path(code_dir).resolve()
    if code.name != "codigo" or code.parent.name != "entrega":
        raise ValueError("Expected a scratch path ending in entrega/codigo")
    if not __debug__ or int(nproc) < 1:
        raise ValueError("Enable assertions and use at least one worker")
    configs = configuration() if configs is None else configs
    validate(configs)
    rev = code.parents[1] / "replica"
    code.mkdir(parents=True, exist_ok=True)
    (code / "experiment-settings.json").write_text(
        json.dumps(configs, sort_keys=True, indent=2, allow_nan=False), encoding="utf8")

    def copy(src, dst):
        dst.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(src, dst)

    for name in ("settings", "design", "engine", "impute", "study", "recursive"):
        copy(METHOD / (name + ".py"), code / (name + ".py"))
    copy(METHOD / "seasonal.py", code / "ribeiro/ribeiro.py")
    copy(HERE / "energy/seasonal-protocol.md", code / "ribeiro/protocolo.md")
    for name in ("energy", "simulation"):
        copy(HERE / name / (name + ".py"), code / (name + ".py"))
    copy(HERE / "simulation/floor.py", code / "floor.py")
    for name in ("years.py", "protocolo.md"):
        copy(HERE / "energy" / name, rev / "energia" / name)
    for name in ("short_check.py", "cronometro.py", "last.py"):
        copy(HERE / "microbiome" / name, code / name)
    for src in sorted((HERE / "microbiome/comparadores").rglob("*.py")):
        copy(src, code / src.relative_to(HERE / "microbiome"))
    for src in sorted((HERE / "microbiome/bridge").iterdir()):
        if src.suffix in (".py", ".zip"):
            copy(src, rev / "ponte" / src.name)
    copy(ROOT / "exports/evaluate.py", code / "evaluate.py")
    copy(HERE / "slice_fit.py", code / "slice_fit.py")
    # Auxiliary entry points use the original relative imports.
    return code


def steps(code, target, level, workers):
    rev = code.parents[1] / "replica"
    if level == 2:
        yield code / "slice_fit.py", target
        if target == "energy":
            yield code / "recursive.py",
            yield code / "ribeiro/ribeiro.py",
        if target == "microbiome":
            yield code / "comparadores/bench.py", "--workers", "1"
        return
    if level != 3:
        raise ValueError("Model fitting is limited to levels 2 and 3")
    if target == "energy":
        yield code / "energy.py",
        yield code / "recursive.py",
        yield code / "ribeiro/ribeiro.py",
        yield code / "ribeiro/ribeiro.py", "--historical", "--csv", ROOT / "data/raw/ribeiro.csv"
        yield rev / "energia/years.py",
    elif target == "simulation":
        yield code / "simulation.py",
        yield code / "floor.py",
    elif target == "microbiome":
        yield code / "cronometro.py",
        yield code / "cronometro.py", "--full"
        yield code / "design.py",
        yield code / "study.py",
        yield code / "comparadores/bench.py", "--workers", str(workers)
        yield code / "short_check.py",
        yield code / "last.py",
        yield rev / "ponte/hidden.py",
        yield rev / "ponte/ajustes.py",
        yield rev / "ponte/tempo.py",
        yield rev / "ponte/grade_eps.py",
        yield rev / "ponte/aviso.py",
        yield rev / "ponte/ponte.py",


def run(code_dir, target, level, nproc, reference):
    """Execute a fit in fresh Python processes, then compare against held-out results."""
    code = Path(code_dir).resolve()
    if target is None or target == "all":
        return [run(code, name, level, nproc, reference) for name in TARGETS]
    if target not in TARGETS:
        raise ValueError(f"Unknown experiment: {target}")
    ref = Path(reference).resolve()
    if ref == code:
        raise ValueError("Reference and generated results must be disjoint")
    env = {**os.environ, **{name: "1" for name in THREADS},
           "SMAP_EXPERIMENT": target, "WORKERS": str(nproc), "PYTHONUTF8": "1",
           "PYTHONHASHSEED": "0", "PYTHONOPTIMIZE": "0"}
    report = dict(target=target, level=level, workers=int(nproc), steps=[], passed=False)
    dest = code / f"verification-{target}.json"
    started = time.monotonic()
    try:
        for program, *args in steps(code, target, level, nproc):
            name = program.relative_to(code.parents[1]).as_posix()
            print(f"[{target}] {name} " + " ".join(map(str,args)), flush=True)
            tic = time.monotonic()
            subprocess.run([sys.executable, "-B", "-X", "utf8", str(program), *map(str,args)],
                           env=env, cwd=program.parent, check=True)
            report["steps"].append(dict(program=name, seconds=time.monotonic()-tic))
        from .equivalence import compare
        report["comparisons"] = compare(code, ref, target, level)
        report["identical"] = all(r["passed"] for r in report["comparisons"])
        report["passed"] = all(r["agrees"] for r in report["comparisons"])
        print(f"[{target}] " + ("identical to the archive" if report["identical"] else "largest change in a score "
              + f"{max(r['max_absolute'] for r in report['comparisons']):.1e}, in a mean "
              + f"{max(r['max_mean_shift'] for r in report['comparisons']):.1e}"), flush=True)
        if not report["passed"]:
            raise AssertionError(f"Archived CRPS diverged. Inspect {dest}")
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        report["seconds"] = time.monotonic() - started
        dest.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf8")
        print(f"[{target}] {report['seconds']:.2f}s, verification: {dest.name}", flush=True)
    return report
