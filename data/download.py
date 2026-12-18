"""Verify the original data, rebuild measured inputs and audit ONS revisions."""
from __future__ import annotations

import argparse
import csv
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __package__:
    from . import fetch
    from .prepare import build_micro, digest, require
else:
    import fetch
    from prepare import build_micro, digest, require

HERE = Path(__file__).resolve().parent
PROCESSED = HERE / "processed"
HASHES = json.loads((HERE / "sha256.json").read_text(encoding="utf8"))
FIRST, LAST = date(2000, 1, 1), date(2026, 10, 12)


def checked(path, expected):
    data = path.read_bytes()
    actual = digest(data)
    require(actual == expected,
            f"SHA-256 mismatch for {path.name}: {actual}. Expected {expected}.")
    return data


def stable_write(path, data):
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / path.name
        staged.write_bytes(data)
        staged.replace(path)


def verify_processed(directory=PROCESSED):
    for name, expected in HASHES["processed"].items():
        checked(directory / name, expected)
    with ZipFile(directory / "inputs.zip") as z:
        items = {s.split()[1]: s.split()[0] for s in
                 (directory / "inputs.sha256").read_text(encoding="ascii").splitlines()}
        require(sorted(items) == sorted(z.namelist()), "Unexpected archive members")
        for name, expected in items.items():
            require(digest(z.read(name)) == expected, f"Invalid checksum for {name}")
    return dict(HASHES["processed"])


def stage_inputs(workdir):
    """Populate a scratch calculation without overwriting a different input."""
    destination = Path(workdir)
    pins = verify_processed()
    for name, expected in pins.items():
        path = destination / name
        if path.exists():
            checked(path, expected)
        else:
            stable_write(path, checked(PROCESSED / name, expected))
    return pins


def fujita(raw, out, offline):
    missing = {}
    for name, expected in HASHES["fujita"].items():
        path = raw / Path(name).name
        if path.exists():
            checked(path, expected)
        else:
            missing[name] = expected
    if offline and missing and not (raw / "Table.zip").exists():
        raise FileNotFoundError(f"Missing Fujita members: {sorted(missing)}")
    for name, payload in fetch.members(raw, missing):
        stable_write(raw / name, payload)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        build_micro(raw, stage)
        for name in ("inputs.zip", "inputs.sha256"):
            payload = checked(stage / name, HASHES["processed"][name])
            stable_write(out / name, payload)
    # Retrospective membership of the study panel is a design input.
    stable_write(out / "series_info.csv", checked(PROCESSED / "series_info.csv",
                                                 HASHES["processed"]["series_info.csv"]))
    print("Fujita v1: 7 SHA-256 checks passed. The measured archive matches byte for byte.")
    return {"members": HASHES["fujita"], "rebuilt": HASHES["processed"]["inputs.zip"]}


def ribeiro(raw, offline):
    path = raw / "ribeiro.csv"
    if not path.exists():
        if offline:
            raise FileNotFoundError(path)
        payload = fetch.request(fetch.RIBEIRO, 100_000)
        require(digest(payload) == HASHES["ribeiro"], "Ribeiro CSV differs. Do not replace the pin.")
        stable_write(path, payload)
    checked(path, HASHES["ribeiro"])
    print("Ribeiro et al.: monthly reference SHA-256 passed.")
    return {"sha256": HASHES["ribeiro"]}


def ons_rows(payload, year):
    """Yield actual SE observations through the cut-off, without rounding or filling."""
    with io.StringIO(payload.decode("utf-8-sig"), newline="") as src:
        for row in csv.DictReader(src, delimiter=";"):
            if row["id_subsistema"].strip() != "SE":
                continue
            day = date.fromisoformat(row["ear_data"])
            require(day.year == year, f"Invalid ONS date in {year}")
            if FIRST <= day <= LAST:
                pct = Decimal(row["ear_verif_subsistema_percentual"].replace(",", "."))
                require(pct.is_finite() and 0 <= pct <= 100, f"Invalid ONS value for {day}")
                yield day, pct


def annual_audit(days, deltas, out):
    """Summarise exact percentage-point differences across all dates, including ties."""
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["start", "end", "n_days", "changed", "abs_over_1e-5_pp",
                     "mean_delta_pp", "mean_abs_pp", "max_abs_pp", "max_date"])
    groups = [[d for d in days if d.year == y] for y in range(FIRST.year, LAST.year + 1)]
    for group in [*groups, days]:
        diff = {d: deltas.get(d, Decimal(0)) for d in group}
        peak = max(group, key=lambda d: abs(diff[d]))
        writer.writerow([group[0], group[-1], len(group), sum(x != 0 for x in diff.values()),
                         sum(abs(x) > Decimal("0.00001") for x in diff.values()),
                         f"{sum(diff.values()) / len(group):.12f}",
                         f"{sum(map(abs, diff.values())) / len(group):.12f}",
                         abs(diff[peak]), peak if diff[peak] else ""])
    stable_write(out / "ons-summary.csv", stream.getvalue().encode("ascii"))


def compare_ons(current, archive, out):
    """Audit downloaded percentages. Only the archived version is an estimation input."""
    pinned = checked(archive, HASHES["processed"]["ear.csv"])
    days = [FIRST + timedelta(days=i) for i in range((LAST-FIRST).days+1)]
    records = list(csv.DictReader(io.StringIO(pinned.decode("ascii"))))
    require([r["data"] for r in records] == [d.isoformat() for d in days], "Archived date mismatch")
    require(sorted(current) == days, "Live ONS calendar is incomplete or has extraneous dates")
    values = io.StringIO()
    changes = io.StringIO()
    w = csv.writer(values, lineterminator="\n")
    c = csv.writer(changes, lineterminator="\n")
    w.writerow(["data", "ear"])
    c.writerow(["date", "study_pp", "downloaded_pp", "downloaded_minus_study_pp"])
    deltas = {}
    for day, row in zip(days, records, strict=True):
        now, then = current[day], Decimal(row["ear"])
        w.writerow([day, now])
        if now != then:
            deltas[day] = now - then
            c.writerow([day, then, now, now - then])
    stable_write(out / "ear-current.csv", values.getvalue().encode("ascii"))
    stable_write(out / "ons-differences.csv", changes.getvalue().encode("ascii"))
    annual_audit(days, deltas, out)
    stable_write(out / "ear.csv", pinned)
    largest = max(deltas, key=lambda d: abs(deltas[d]), default=None)
    count = sum(abs(v) > Decimal("0.00001") for v in deltas.values())
    print(f"ONS: {len(days)} days, {len(deltas)} numerical differences, {count} over 1e-5 pp.")
    if largest:
        print(f"WARNING: peak absolute difference {abs(deltas[largest])} pp on {largest}. "
              "All fits retain the 2026-10-12 vintage. See ons-differences.csv.", file=sys.stderr)
    return {"dates": len(days), "differences": len(deltas),
            "above_1e-5_pp": count, "peak_date": largest.isoformat() if largest else None,
            "max_abs_pp": str(abs(deltas[largest])) if largest else "0",
            "output_sha256": {name:digest((out / name).read_bytes()) for name in
                              ("ear-current.csv", "ons-differences.csv", "ons-summary.csv")},
            "fit_input_sha256": digest(pinned)}


def ons(raw, out, offline):
    status, current = {}, {}
    for name, expected in HASHES["ons"].items():
        year = int(name[4:8])
        target = raw / name
        if target.exists():
            # A changed cached pin could be corruption. Do not reinterpret it as a revision.
            payload = checked(target, expected)
        elif offline:
            raise FileNotFoundError(target)
        else:
            payload = fetch.request(fetch.ONS.format(year), 1_000_000)
            actual = digest(payload)
            if actual != expected:
                print(f"WARNING: ONS {year} bytes differ from the 2026-12-18 audit. "
                      "Quarantining this download. It will never be used for fits.", file=sys.stderr)
                target = raw / "revisions" / f"{year}-{actual}.csv"
            stable_write(target, payload)
        actual = digest(payload)
        status[name] = {"sha256": actual, "pinned": actual == expected,
                        "expected_sha256": expected}
        for day, value in ons_rows(payload, year):
            require(day not in current, f"Duplicate SE observation for {day}")
            current[day] = value
    return {"sources": status, **compare_ons(current, PROCESSED / "ear.csv", out)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("ons", "fujita", "ribeiro"))
    parser.add_argument("--raw", type=Path, default=HERE / "raw")
    parser.add_argument("--out", type=Path, default=HERE / "rebuilt")
    parser.add_argument("--offline", action="store_true", help="Read local raw files only.")
    parser.add_argument("--check", action="store_true", help="Check the four packaged inputs only.")
    parser.add_argument("--strict-ons", action="store_true", help="Stop if an annual SHA differs.")
    args = parser.parse_args()
    if args.check:
        verify_processed()
        print("All four packaged inputs and seven archive members match SHA-256.")
        return
    if any(path.resolve().is_relative_to(PROCESSED.resolve()) for path in (args.out, args.raw)):
        parser.error("Use a scratch destination outside data/processed.")
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"utc": datetime.now(timezone.utc).isoformat(), "offline": args.offline}
    if args.only in (None, "fujita"):
        report["fujita"] = fujita(args.raw, args.out, args.offline)
    if args.only in (None, "ribeiro"):
        report["ribeiro"] = ribeiro(args.raw, args.offline)
    if args.only in (None, "ons"):
        report["ons"] = ons(args.raw, args.out, args.offline)
    if args.only is None:
        report["processed"] = verify_processed(args.out)
    name = ("audit-" + args.only if args.only else "audit") + ".json"
    stable_write(args.out / name, (json.dumps(report, indent=2) + "\n").encode("ascii"))
    if args.strict_ons and "ons" in report:
        if any(not item["pinned"] for item in report["ons"]["sources"].values()):
            raise SystemExit("ONS checksums changed. See the audit report.")


if __name__ == "__main__":
    main()
