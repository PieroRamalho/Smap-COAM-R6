"""Rebuild the two LaTeX result trees from the predictions in a staged workspace.

Use run_all.py to unpack results, install the engine in the workspace, and run
the publication gate. No input manuscript or reference TeX is used here.
"""
from pathlib import Path
import argparse
import csv
import os
import shutil
import subprocess
import sys
import time
if __package__:
    from .lineage import trace
else:
    from lineage import trace

HERE = Path(__file__).resolve().parent


def run(path, *args):
    """Original analysis scripts use __file__ to locate their inputs."""
    print("+", path.name, *args, flush=True)
    start = time.monotonic()
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(path), *args],
                   check=True, cwd=path.parent)
    print(f"{path.name} finished in {time.monotonic() - start:.2f} s", flush=True)


def stage(work):
    code, rev = work / "entrega/codigo", work / "replica"
    # Avoid running any analysis against unprepared folders or the source tree.
    required = [code / p for p in ("design.py", "inputs.zip", "inputs.sha256", "series_info.csv",
                "experiment-settings.json",
                "folds.csv", "micro/test.csv", "simulation/test.csv", "simulation_bounded/test.csv",
                "short_check/test.csv", "last_scores.csv", "none_scores.csv", "none_choices.csv", "floor_scores.csv",
                "comparadores/results/scores.csv",
                "energy_v2/test.csv", "ribeiro/forecasts.csv")]
    required += [rev / p for p in ("ponte/ponte.py", "ponte/history.zip",
                 "ponte/eps_grid.csv", "ponte/clip_pred.csv", "ponte/presence_eps_ma_pred.csv", "ponte/hidden.csv", "ponte/h7_ma_pred.csv",
                 "energia/calendar.csv")]
    missing = [str(p.relative_to(work)) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError("Prepare the run workspace with run_all.py first. "
                                "Missing inputs: " + ", ".join(missing))
    for root in (code.parent, rev):
        for doc in ("artigo", "suplemento"):
            (root / doc).mkdir(exist_ok=True)
    for name in ("evaluate", "calibrate", "removal", "extract", "crossing_check", "publish"):
        shutil.copyfile(HERE / (name + ".py"), code / (name + ".py"))
    for name in ("diagnosticos", "limites", "precision", "energia/tables", "energia/audit_bridge",
                 "energia/audit_diagnostics", "energia/aviso_ma", "ponte/conferir", "ponte/escrever"):
        shutil.copyfile(HERE / (name + ".py"), rev / (name + ".py"))
    return code, rev


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="staged scratch directory")
    parser.add_argument("--audit", action="store_true", help="also recompute independent checks")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O, the scientific checks use assertions.")
    for setting in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[setting] = "1"
    os.environ.pop("PYTHONOPTIMIZE", None)
    os.environ["SMAP_EXPERIMENT"] = "microbiome"
    code, rev = stage(args.work.resolve())

    # Build every intermediate required by publish.py, even if old tables exist.
    run(code / "evaluate.py")
    run(code / "removal.py", "--full")
    run(code / "calibrate.py")
    run(code / "crossing_check.py")
    run(HERE / "delta.py", str(code), str(code / "tables"))
    run(code / "extract.py")
    run(code / "publish.py")
    for section, tables in (("artigo", ("laws", "chosen", "energy_scores")),
                            ("suplemento", ("laws_control", "benchmark_h", "anchor",
                                            "energy_settings", "support", "ribeiro"))):
        for table in tables:
            name = table + ".tex"
            shutil.copyfile(code.parent / section / name, rev / section / name)

    # Produce the matched analyses from disaggregated forecasts. The first
    # two row sets from publish.py are checked again before adding intervals.
    for item in ("diagnosticos", "limites", "precision", "energia/tables", "ponte/ponte", "ponte/escrever"):
        run(rev / (item + ".py"))
    for source, dest in (("energia/sensitivity.tex", "artigo/years.tex"),
                         ("energia/sensitivity_full.tex", "suplemento/years_full.tex"),
                         ("ponte/ponte.tex", "suplemento/bridge.tex")):
        shutil.copyfile(rev / source, rev / dest)

    if args.audit:
        for item in ("ponte/conferir", "energia/audit_bridge", "energia/audit_diagnostics"):
            run(rev / (item + ".py"))
    fields = list(trace(rev))
    with (rev / "result-fields.csv").open("w", encoding="utf-8", newline="") as f:
        ledger = csv.writer(f)
        ledger.writerow(("file", "field", "tex", "writer", "input"))
        ledger.writerows(fields)
    print(f"Candidate result files written to {rev}.", flush=True)


if __name__ == "__main__":
    main()
