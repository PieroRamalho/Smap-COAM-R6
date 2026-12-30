"""Rebuild the result archives and their index from a finished run workspace.

    python results/pack.py <workspace>

The workspace has the layout written by run_all.py --level 3. File lists follow
the experiments, so a fit that produced no warning leaves no retry file behind.
Compression metadata is fixed, and equal inputs give equal archives.
"""
from hashlib import sha256
from pathlib import Path
import json
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
CODE = "entrega/codigo/"
FOUR = ("choices.csv", "forecast.npz", "test.csv", "validation.csv")
TRIALS = ("clip", "eps", "legacy", "ma", "presence", "presence_ma", "presence_eps",
          "presence_eps_ma", "tau", "time")


def contents(work):
    def folders(path, names, keep=lambda name: True):
        for folder in sorted(p for p in (work / path).iterdir() if p.is_dir() and keep(p.name)):
            yield from (f"{path}/{folder.name}/{n}" for n in names)

    def existing(path, names):
        return [f"{path}/{n}" for n in names if (work / path / n).is_file()]

    energy = CODE + "energy_v2"
    yield "boundary.zip", [*[f"replica/ponte/{t}_{kind}.csv" for t in TRIALS for kind in ("choices", "pred")],
                           *[f"replica/ponte/h{h}_{t}_{kind}.csv" for h in (3, 7) for t in ("eps", "ma", "presence", "presence_ma")
                             for kind in ("choices", "pred")],
                           "replica/ponte/eps_grid.csv", "replica/ponte/hidden.csv",
                           *existing("replica/ponte", [f"retry_{n}.csv" for n in ("choices", "fits", "pred", "summary")])]
    yield "comparators.zip", [CODE + "comparadores/results/" + n for n in ("choices.csv", "scores.csv")]
    yield "design.zip", [CODE + n for n in ("folds.csv", "manifest.csv", "screen.csv", "tables/short_check.csv",
                                            "timing_model.csv", "timing_screen.csv")]
    yield "energy.zip", [energy + "/choices.csv", energy + "/test.csv", *folders(energy, (*FOUR, "screen.csv")),
                         *[f"{energy}/monthly_1/{n}.csv" for n in ("recursive", "recursive_fixed")],
                         *[CODE + f"ribeiro/{n}.csv" for n in ("ar", "forecasts", "means", "monthly", "parameters",
                                                                "reference", "reference_parameters")],
                         "replica/energia/calendar.csv", *folders("replica/energia/runs", (*FOUR, "screen.csv"))]
    # Smaller libraries stay in the combined tables only.
    yield "microbiome.zip", [CODE + "micro/choices.csv", CODE + "micro/test.csv",
                             *folders(CODE + "micro", FOUR, lambda n: n.endswith("_7"))]
    yield "short.zip", [CODE + "short_check/" + n for n in ("choices.csv", "test.csv")]
    yield "last.zip", [CODE + "last_scores.csv"]
    yield "none.zip", [CODE + "none_choices.csv", CODE + "none_scores.csv"]
    yield "floor.zip", [CODE + "floor_scores.csv"]
    yield "simulation.zip", [f for d in ("simulation", "simulation_bounded") for f in
                             (CODE + d + "/choices.csv", CODE + d + "/test.csv", *folders(CODE + d, FOUR))]


def main(work):
    work = Path(work).resolve()
    index = {}
    for name, files in contents(work):
        files = sorted(files)
        if len(files) != len(set(files)):
            raise ValueError("Duplicate entry in " + name)
        spec = {}
        with ZipFile(HERE / name, "w", ZIP_DEFLATED, compresslevel=9) as z:
            for f in files:
                data = (work / f).read_bytes()
                spec[f] = sha256(data).hexdigest()
                info = ZipInfo(f, (2026, 12, 22, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, data, compresslevel=9)
        index[name] = {"files": spec, "sha256": sha256((HERE / name).read_bytes()).hexdigest()}
        print(name, len(files), "files", round((HERE / name).stat().st_size/1e6, 1), "MB")
    (HERE / "index.json").write_text(json.dumps(index, indent=1, sort_keys=True) + "\n", encoding="utf8", newline="\n")
    lines = [f"{sha256((HERE / n).read_bytes()).hexdigest()}  {n}" for n in ("index.json", *sorted(index))]
    (HERE / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    print(sum(len(v["files"]) for v in index.values()), "files in all")


if __name__ == "__main__":
    main(sys.argv[1])
