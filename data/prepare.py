"""Pure Python conversion of the seven SHA-256-pinned members of Fujita v1."""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import math
import struct
import zipfile
from pathlib import Path

GROUPS = ("SA", "SB", "SC", "WA", "WB", "WC")
N = 6 * 8 * 110


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_qc(rds: bytes):
    """Read four columns from this specific XDR data frame without R or deserialisation.

    The positions are byte offsets in the uncompressed, pinned RDS. Each points
    to a vector header (type/flags and length). The two character columns have
    fixed-length ASCII entries. This parser accepts only the v1 file.
    """
    require(digest(rds) == "0a5875a7925840b41676a5cfa4d886aeeda38d958eefef73a9226cc46c4d43fe",
            "Unexpected sample_info.rds")
    buf = gzip.decompress(rds)

    def vector(offset, kind, fmt):
        require(struct.unpack_from(">II", buf, offset) == (kind, N), "Unexpected RDS vector")
        return struct.unpack_from(">" + str(N) + fmt, buf, offset + 8)

    def strings(offset, width):
        require(struct.unpack_from(">II", buf, offset) == (0x20010, N), "Unexpected string vector")
        for pos in range(offset + 8, offset + 8 + (8 + width) * N, 8 + width):
            require(struct.unpack_from(">II", buf, pos) == (0x40009, width), "Unexpected RDS entry")
            yield buf[pos + 8: pos + 8 + width].decode("ascii")

    days = vector(31, 14, "d")
    reps = vector(192775, 0x2000D, "i")
    groups, missing = strings(235237, 2), strings(288045, 1)
    result = {}
    for day, rep, group, flag in zip(days, reps, groups, missing, strict=True):
        key = (group, rep, int(day))
        require(group in GROUPS and 1 <= rep <= 8 and day.is_integer() and 1 <= day <= 110,
                "Invalid sample identity")
        require(flag in ("Y", "N") and key not in result, "Invalid or repeated QC flag")
        result[key] = flag
    return result


def measured(raw: Path):
    """Keep source decimal strings for available, finite observations only."""
    flags = read_qc((raw / "sample_info.rds").read_bytes())
    qc = io.StringIO()
    w = csv.writer(qc, lineterminator="\n")
    w.writerow(["treat2", "replicate.id", "time", "missing"])
    for key, flag in sorted(flags.items()):
        w.writerow([*key, flag])
    yield "sample_info.csv", qc.getvalue().encode("ascii")

    for group in GROUPS:
        table = io.StringIO()
        writer = csv.writer(table, lineterminator="\n")
        seen = set()
        with (raw / f"ra_base_all.rep_{group}.csv").open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            require(header[:2] == ["time", "replicate"], "Unexpected abundance table")
            require(all(c.startswith("X_") for c in header[2:]), "Unexpected ASV identifier")
            writer.writerow(header)
            for row in reader:
                key = (group, int(row[1]), int(row[0]))
                require(len(row) == len(header) and key not in seen, f"Bad row {key}")
                seen.add(key)
                observed = flags[key] == "N"
                keep = []
                for value in row[2:]:
                    if not observed or value in {"", "NA"} or not math.isfinite(float(value)):
                        keep.append("")
                    else:
                        require(0 <= float(value) <= 1, "Out-of-range abundance")
                        keep.append(value)
                writer.writerow(row[:2] + keep)
        require(len(seen) == 880, f"Incomplete replicate grid {group}")
        yield f"abundance_{group}.csv", table.getvalue().encode("ascii")


def build_micro(raw: Path, out: Path):
    """Create a byte-stable archive, independent of zlib, timestamps and OS."""
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    with zipfile.ZipFile(out / "inputs.zip", "w") as z:
        for name, payload in measured(raw):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, payload, compress_type=zipfile.ZIP_STORED)
            manifest.append(f"{digest(payload)}  {name}\n")
    (out / "inputs.sha256").write_bytes("".join(manifest).encode("ascii"))
