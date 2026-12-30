"""Test the paper at displayed precision and guard the source of each result."""
from pathlib import Path
import csv
import json
import re
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
BASELINE = PAPER / "reference"
sys.path.insert(0, str(ROOT))

from exports.lineage import MACROS, OUTPUTS, TABLES, cells, check, definitions, trace


@pytest.fixture(scope="module")
def staged():
    """Use verified level-1 artifacts, invoking the public driver if missing."""
    from run_all import latest
    try:
        work = Path(latest(1))
        if not (work / "replica/result-fields.csv").is_file():
            raise FileNotFoundError
    except FileNotFoundError:
        subprocess.run([sys.executable, str(ROOT / "run_all.py"), "--level", "1", "--only", "tables"],
                       cwd=ROOT, check=True)
        work = Path(latest(1))
    return work


def test_result_regression(staged):
    for candidate in (staged / "replica", PAPER / "generated"):
        result = check(candidate, BASELINE)
        assert result["macros"] == 342
        assert result["tables"] == 25
        assert result["numeric_cells"] == 1188


def test_export_routes_and_field_ledger(staged):
    # The exporter records fields in its scratch workspace before paper assembly.
    # Compare them to the expected TeX independently of the final PDFs.
    with (staged / "replica/result-fields.csv").open(encoding="utf8", newline="") as f:
        ledger = list(csv.reader(f))
    assert ledger[0] == ["file", "field", "tex", "writer", "input"]
    assert ledger[1:] == [list(row) for row in trace(BASELINE)]
    assert len({(r[0], r[1]) for r in ledger[1:]}) == len(ledger) - 1
    for _, _, _, script, inputs in ledger[1:]:
        assert (ROOT / script).is_file()
        assert inputs and ".tex" not in inputs
    assert not any(p.suffix == ".tex" for p in (ROOT / "exports").rglob("*"))
    # Avoid false completeness if a new command or row is added outside a registry.
    assert (set(definitions(BASELINE)) | set(definitions(BASELINE, "artigo/bound.tex"))
            | set(definitions(BASELINE, "artigo/gap_values.tex"))
            | set(definitions(BASELINE, "artigo/precision.tex"))) == set(MACROS)
    assert {p.relative_to(BASELINE).as_posix() for p in BASELINE.rglob("*.tex")} == set(OUTPUTS)
    for f in TABLES:
        assert list(cells(BASELINE, f)) == list(cells(staged / "replica", f))


def test_manuscript_uses_only_generated_empirical_tables():
    # The first three tables are definitions and a comparison dictionary.
    # Every other table is either a tablefile or a complete generated section.
    routed = set()
    for part in ("artigo", "suplemento"):
        for source in (PAPER / part).glob("*.tex"):
            s = source.read_text(encoding="utf8")
            assert not set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", s)) & set(MACROS)
            for table in re.findall(r"\\begin\{table\}(.*?)\\end\{table\}", s, re.S):
                if source.name in {"theory.tex", "design.tex"}:
                    assert not re.search(r"(?<![\w.])[-+]?\d+\.\d+", table)
                    continue
                [fragment] = re.findall(r"\\tablefile\s+([a-z_]+\.tex)", table)
                routed.add(part + "/" + fragment)
                # No alternative inline empirical rows below the column header.
                body = table.split(r"\midrule", 1)[1].split(r"\botrule", 1)[0]
                assert body.strip() == r"\tablefile " + fragment
            for nested in re.findall(r"\\input\{(bridge|years_full)\}", s):
                routed.add(f"{part}/{nested}.tex")
    assert routed == set(TABLES)


def test_fixed_statements(staged):
    """Check numeric claims written as words in the article and supplement."""
    code = staged / "entrega/codigo"

    def read(name):
        with (code / name).open(encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))

    assert len(read("tables/grid_diagnosis.csv")) == 45
    # The article states that the approximation changes the sign in two series.
    assert sum(float(r["integral"]) * float(r["grid"]) < 0 for r in read("tables/grid_diagnosis.csv")) == 2
    for r in read("tables/free_comparisons.csv"):
        if r["method"] not in {"Z_TS", "ZM_TS"}:
            assert float(r["pct"]) < 0
    zero = [r for r in read("tables/contrasts.csv") if
            (r["k"], r["first"], r["second"], r["sub"]) == ("7", "B_ANCHOR", "B_TS", "all")]
    assert {r["h"]: f'{float(r["pct"]):.2f}' for r in zero} == {"1": "0.00", "3": "-0.11", "7": "0.00"}
    for panel in range(32):
        assert len(read(f"simulation/S_{panel}_7/test.csv")) == 54
    with (staged / "replica/diagnosticos/intervals.csv").open(encoding="utf8", newline="") as f:
        ranges = list(csv.DictReader(f))
    assert len(ranges) == 60
    for row in ranges:
        if row["first"] == "ZM_TS" and row["second"] == "ZM_TIME":
            assert float(row["hi"]) < 0
        if row["first"] == "ZM_TS" and row["second"] == "Z_TS":
            assert float(row["lo"]) <= 0 <= float(row["hi"])


@pytest.mark.parametrize("filename", ["artigo/numbers.tex", "suplemento/bridge.tex"])
def test_gate_rejects_edits(tmp_path, filename):
    # Mutate one digit only in the disposable candidate. The reference is immutable.
    for name in OUTPUTS:
        out = tmp_path / name
        out.parent.mkdir(exist_ok=True)
        shutil.copyfile(BASELINE / name, out)
    bad = tmp_path / filename
    s = bad.read_text(encoding="utf8")
    bad.write_text(re.sub(r"\d", lambda m: str((int(m[0]) + 1) % 10), s, count=1), encoding="utf8")
    with pytest.raises(ValueError, match="LaTeX regression failed"):
        check(tmp_path, BASELINE)


def test_second_platform_sentence_matches_its_record():
    """Supplement S5 states these counts in fixed text."""
    record = json.loads((ROOT/"verification/evidence/second-platform-micro.json").read_text())
    moved = record["folds_with_a_score_moving_more_than_2e_5"]
    assert (len(moved), record["folds"], record["origins"]) == (7, 1080, 42124)
    assert max(m["largest"] for m in moved) < 0.011
    for horizon in record["medians"].values():
        for contrast in horizon.values():
            assert f'{contrast["repeat"]:.2f}' == f'{contrast["archive"]:.2f}'
            assert contrast["wins"][0] == contrast["wins"][1]
    text = " ".join((ROOT/"paper/suplemento/protocol.tex").read_text(encoding="utf8").split())
    assert r"In 7 of the 1,080 folds some score changed by more than $2\times10^{-5}$, by 0.011 at most" in text
