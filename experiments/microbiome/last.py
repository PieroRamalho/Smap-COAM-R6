"""Repeat the screening and the microbial fits under two other treatments of missing delays.

The rule "last" carries the last observed value forward. The rule "none" discards every delay
vector with a missing coordinate. Each run uses its own folder, so no file of the main
experiment is read or replaced.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys

import pandas as pd

D = Path(__file__).resolve().parent
FILES = ("settings.py", "design.py", "engine.py", "impute.py", "study.py",
         "inputs.zip", "inputs.sha256", "series_info.csv")
KEEP = ["serie", "fold", "h", "k", "rep", "day", "y", "Z_GLOBAL", "Z_TIME", "Z_TS", "ZM_GLOBAL", "ZM_TIME", "ZM_TS"]
CHOICES = ["serie", "fold", "h", "k", "model", "E", "tau", "theta", "H", "val", "validopt", "testopt", "m", "short"]


def repeat(rule):
    work = D / rule
    work.mkdir(exist_ok=True)
    for name in FILES:
        shutil.copyfile(D / name, work / name)
    settings = json.loads((D / "experiment-settings.json").read_text(encoding="utf8"))
    settings["microbiome"]["imputation"] = rule
    (work / "experiment-settings.json").write_text(json.dumps(settings, sort_keys=True, indent=2), encoding="utf8")
    env = {**os.environ, "SMAP_EXPERIMENT": "microbiome"}
    for program in ("design.py", "study.py"):
        subprocess.run([sys.executable, str(work / program)], cwd=work, env=env, check=True)
    scores = pd.read_csv(work / "micro/test.csv", float_precision="round_trip")
    scores.loc[scores.k == 7, KEEP].to_csv(D / f"{rule}_scores.csv", index=False)
    if rule == "none":
        choices = pd.read_csv(work / "micro/choices.csv", float_precision="round_trip")
        used = choices.model.isin(KEEP) & (choices.k == 7)
        choices.loc[used, CHOICES].to_csv(D / "none_choices.csv", index=False)


def main():
    for rule in ("last", "none"):
        repeat(rule)


if __name__ == "__main__":
    main()
