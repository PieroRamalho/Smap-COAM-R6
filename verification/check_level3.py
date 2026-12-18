"""Read-only audit of a completed full run against every archived CSV and NPZ."""
import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile


CODE = "entrega/codigo/"
CLOCKS = {
    CODE + "timing_model.csv": ["global_ma0", "local_ma0", "global_ma1", "local_ma1"],
    CODE + "timing_screen.csv": ["fast", "simplex"],
    CODE + "comparadores/results/choices.csv": ["seconds"],
}
HISTORICAL = CODE + "ribeiro/reference.csv"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def compare_fields(name, actual, archived, observations):
    """Check row order and every retained field, without rounding or rescaling scores."""
    a = list(csv.reader(io.StringIO(actual.decode("utf-8-sig"))))
    b = list(csv.reader(io.StringIO(archived.decode("utf-8-sig"))))
    require(len(a) == len(b) > 1, name + " row count")
    for table in (a, b):
        require(len(set(table[0])) == len(table[0]), name + " duplicate fields")
        require(all(len(r) == len(table[0]) for r in table), name + " malformed CSV")
    if name == HISTORICAL:
        require("y" not in b[0] and "y" in a[0], name + " unexpected columns")
        y = a[0].index("y")
        month = a[0].index("month")
        require(all(float(r[y]) == observations[r[month]] for r in a[1:]),
                name + " monthly observation differs from the verified source")
        for row in a:
            row.pop(y)
        fields = ["y checked against source"]
    else:
        fields = CLOCKS[name]
        require(a[0] == b[0], name + " header")
        for column in fields:
            i = a[0].index(column)
            for table in (a, b):
                for row in table[1:]:
                    elapsed = float(row[i])
                    require(math.isfinite(elapsed) and elapsed >= 0, name + " invalid duration")
                    row[i] = ""
    require(a == b, name + " non-timing fields differ")
    return dict(rows=len(a)-1, separate_fields=fields)


def inputs(root, work):
    data = root / "data"
    pins = read(data / "sha256.json")
    files = {Path(k).name: v for k, v in pins["fujita"].items()}
    files.update(pins["ons"])
    files["ribeiro.csv"] = pins["ribeiro"]
    for name, expected in files.items():
        require(sha(data / "raw" / name) == expected, "source mismatch " + name)
    audit = read(data / "rebuilt/audit.json")
    require(all(item["pinned"] for item in audit["ons"]["sources"].values()),
            "The live ONS download differs from the pinned audit vintage")
    for folder in (data / "processed", data / "rebuilt", work / CODE):
        for name, expected in pins["processed"].items():
            require(sha(folder / name) == expected, "input mismatch " + name)
    with (data / "raw/ribeiro.csv").open(encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        day = table.fieldnames[1]
        observations = {datetime.strptime(r[day], "%d/%m/%Y").strftime("%Y-%m"):
                        float(r["val_eaconsimp4"]) / 100 for r in table}
    return observations, dict(sources=len(files), processed=len(pins["processed"]))


def check_files(root, work, observations):
    results = root / "results"
    pins = {}
    for line in (results / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, filename = line.split("  ")
        require(sha(results / filename) == expected, filename)
        pins[filename] = expected
    index = read(results / "index.json")
    require(set(pins) == set(index) | {"index.json"}, "archive inventory")
    report = {}
    for archive, spec in index.items():
        checked = report[archive] = dict(files=len(spec["files"]), byte_equal=0, field_checks={})
        with ZipFile(results / archive) as source:
            require(sorted(source.namelist()) == sorted(spec["files"]), archive)
            for name, expected in spec["files"].items():
                path = work / name
                if sha(path) == expected:
                    checked["byte_equal"] += 1
                else:
                    require(name in CLOCKS or name == HISTORICAL, "SHA-256 differs for " + name)
                    baseline = source.read(name)
                    require(hashlib.sha256(baseline).hexdigest() == expected, name)
                    checked["field_checks"][name] = compare_fields(
                        name, path.read_bytes(), baseline, observations)
    return report


def audit(root):
    runs = root / ".runs"
    work = runs / read(runs / "latest-3.json")["directory"]
    record = read(work / "manifest.json")
    stages = {"download", "energy", "simulation", "microbiome", "tables", "figures", "paper"}
    require(record["level"] == 3 and record["scope"] == "all" and set(record["steps"]) == stages,
            "Run the full level 3 without --only first")
    for path, expected in record["sources"].items():
        require(sha(root / path) == expected, "changed input " + path)
    for stage, value in record["steps"].items():
        require(value["ok"] and value["outputs"], "incomplete stage " + stage)
        for path, expected in value["outputs"].items():
            require(sha(root / path) == expected, "changed output " + path)
    observations, counts = inputs(root, work)
    return dict(revision=record["git_commit"], fingerprint=record["fingerprint"],
                inputs=counts, archives=check_files(root, work, observations))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                     help="Checkout containing the completed full run")
    print(json.dumps(audit(cli.parse_args().root.resolve()), indent=2))
