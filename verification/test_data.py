"""Offline invariants for the analysis inputs, with no dependencies on legacy archives."""
import csv
from hashlib import sha256
from io import TextIOWrapper
import math
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.download import HASHES, PROCESSED, compare_ons, ons_rows, stage_inputs
from data.prepare import GROUPS


def test_stage_inputs_refuses_changed_files(tmp_path):
    stage_inputs(tmp_path)
    assert {f.name for f in tmp_path.iterdir()} == set(HASHES["processed"])
    (tmp_path / "ear.csv").write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        stage_inputs(tmp_path)
    assert (tmp_path / "ear.csv").read_bytes() == b"changed"


def test_observations_and_control_panel():
    with (PROCESSED / "series_info.csv").open(encoding="ascii") as f:
        series = list(csv.DictReader(f))
    assert len({s["serie"] for s in series}) == len(series) == 45
    assert {s["conjunto"] for s in series} == set("ABC")
    h = sha256()
    n = zeros = total = 0
    with ZipFile(PROCESSED / "inputs.zip") as z:
        with TextIOWrapper(z.open("sample_info.csv"), encoding="ascii") as f:
            flags = {(x["treat2"], int(x["replicate.id"]), int(x["time"])): x["missing"]
                     for x in csv.DictReader(f)}
        assert len(flags) == 5280 and sum(v == "N" for v in flags.values()) == 4761
        for group in GROUPS:
            wanted = {s["serie"][3:] for s in series if s["tratamento"] == group}
            with TextIOWrapper(z.open(f"abundance_{group}.csv"), encoding="ascii") as f:
                rows = sorted(csv.DictReader(f), key=lambda x: (int(x["replicate"]), int(x["time"])))
            assert len(rows) == 880 and wanted <= set(rows[0])
            for i, row in enumerate(rows):
                day, rep = int(row.pop("time")), int(row.pop("replicate"))
                assert (rep - 1, day - 1) == divmod(i, 110)
                for taxon, value in row.items():
                    if value:
                        assert flags[group, rep, day] == "N"
                        v = float(value)
                        assert math.isfinite(v) and 0 <= v <= 1
                        total += 1
                        if taxon in wanted:
                            n += 1
                            zeros += v == 0
                    # Sentinel for hashing only. Missing cells stay empty in the analysis.
                    h.update(struct.pack("<d", float(value) if value else -1.))
    assert (total, n, zeros) == (645455, 35869, 16164)
    # Independent digest of the original pandas round-trip arrays after applying QC,
    # including all non-target taxa used in the compositional comparator.
    assert h.hexdigest() == "77bc915ac41c2b2c00b5fa6276b9739c51d01ed5b668609f1b654ccdc40403cd"


def test_ons_subsystem_cutoff_and_integrity(tmp_path):
    sample = (b"id_subsistema;ear_data;ear_verif_subsistema_percentual\n"
              b"SE;2026-10-12;55.5298\nNE;2026-10-12;40\nSE;2026-10-13;54\n")
    one = dict(ons_rows(sample, 2026))
    assert len(one) == 1 and str(next(iter(one.values()))) == "55.5298"
    with pytest.raises(ValueError, match="incomplete"):
        compare_ons(one, PROCESSED / "ear.csv", tmp_path)
    assert not list(tmp_path.iterdir())


def test_ons_revision_never_enters_the_fit(tmp_path):
    from datetime import date
    from decimal import Decimal

    path = PROCESSED / "ear.csv"
    with path.open(encoding="ascii") as f:
        rows = {date.fromisoformat(r["data"]): Decimal(r["ear"]) for r in csv.DictReader(f)}
    rows[date(2026, 2, 12)] = Decimal("53.3474")
    audit = compare_ons(rows, path, tmp_path)
    assert audit["dates"] == 9782 and audit["differences"] == 1
    assert audit["max_abs_pp"] == "0.1552"
    assert (tmp_path / "ear.csv").read_bytes() == path.read_bytes()
    assert (tmp_path / "ear-current.csv").read_bytes() != path.read_bytes()
