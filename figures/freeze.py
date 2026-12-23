"""Store the plotted coordinates of a finished workspace as the regression baseline.

    python figures/freeze.py <workspace>

Use it only after a deliberate change of the results. The names are fixed by the
existing inventory, and the comparison itself is in build.py.
"""
from hashlib import sha256
from pathlib import Path
import json
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent


def main(work):
    names = json.loads((HERE / "plot-hashes.json").read_text(encoding="utf8"))
    fresh = {}
    with ZipFile(HERE / "plot-reference.zip", "w", ZIP_DEFLATED, compresslevel=9) as z:
        for name in names:
            data = (Path(work) / "replica" / name).read_bytes().replace(b"\r\n", b"\n")
            fresh[name] = sha256(data).hexdigest()
            info = ZipInfo(name, (2026, 12, 22, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data, compresslevel=9)
    (HERE / "plot-hashes.json").write_text(json.dumps(fresh, indent=2) + "\n", encoding="utf8", newline="\n")
    print(len(fresh), "plot inputs stored")


if __name__ == "__main__":
    main(sys.argv[1])
