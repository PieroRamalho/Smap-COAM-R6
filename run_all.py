"""Reproduce the ARMA–EDM study without changing its reference files."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace
from uuid import uuid4
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / ".runs"
RES = ROOT / "results"
PAPER = ROOT / "paper"
THREADS = ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")
for var in THREADS:
    os.environ[var] = "1"
os.environ.update(PYTHONUTF8="1", PYTHONHASHSEED="0", MPLBACKEND="Agg")
from experiments import drivers
from data.download import stage_inputs, verify_processed
from exports.lineage import check, OUTPUTS


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                   encoding="utf8", newline="\n")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def cmd(*args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", *map(str, args)], cwd=ROOT, check=True)


def git(*args):
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), *args],
            text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def archives():
    for line in (RES / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        h, name = line.split("  ")
        if Path(name).name != name or sha(RES / name) != h:
            raise ValueError("Invalid research archive: " + name)
    return read(RES / "index.json")


def unpack(work, index):
    for filename, spec in index.items():
        with ZipFile(RES / filename) as z:
            if set(z.namelist()) != set(spec["files"]) or len(z.namelist()) != len(spec["files"]):
                raise ValueError(filename)
            for n, expected in spec["files"].items():
                dst = work / n
                if not dst.resolve().is_relative_to(work.resolve()):
                    raise ValueError(n)
                if dst.is_file() and sha(dst) == expected:
                    continue
                data = z.read(n)
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError(n)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
    return work / "entrega/codigo"


def reference():
    return unpack(RUNS / ("ref-" + sha(RES / "index.json")[:12]), archives())


def outputs_valid(step):
    """Check every saved file before trusting a completed stage."""
    return bool(step.get("ok") and step.get("outputs")) and all(
        (ROOT / n).is_file() and sha(ROOT / n) == h for n,h in step["outputs"].items())


def workspace_name(runs, level, fingerprint, force):
    """A changed completed fit must never resume from its old 'ok' markers."""
    key = f"l{level}-{fingerprint[:14]}"
    index = runs / (key + ".json")
    name = read(index)["directory"] if index.exists() else key
    log = runs / name / "manifest.json"
    damaged = False
    if log.exists():
        previous = read(log)
        damaged = previous["fingerprint"] != fingerprint or any(
            not outputs_valid(item) for target,item in previous["steps"].items()
            if target in drivers.TARGETS and item.get("ok"))
    if force or damaged:
        name = key + "-" + uuid4().hex[:8]
        print("Starting a clean run. Previous workspace retained.", flush=True)
    save(index, {"directory":name})
    return name


def latest(level):
    pointer = RUNS / f"latest-{level}.json"
    if not pointer.is_file():
        raise FileNotFoundError(f"Run python run_all.py --level {level} first")
    work = RUNS / read(pointer)["directory"]
    record = read(work / "manifest.json")
    current = provenance(drivers.configuration(), SimpleNamespace(
        level=level,nproc=record["workers"],only=record.get("scope","all")))
    if current["fingerprint"] != record["fingerprint"]:
        raise FileNotFoundError("Cached run belongs to other inputs, source or environment.")
    if not all(outputs_valid(s) for s in record["steps"].values()):
        raise FileNotFoundError("Cached outputs are incomplete or modified.")
    return work


def provenance(cfg, args):
    freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    # Never write authenticated URLs or local installation paths to a run record.
    packages = [line if "==" in line and "@" not in line and "://" not in line
                else line.split(" @ ")[0] + " [local or unpinned]" if " @ " in line
                else "[unversioned package]" for line in freeze.splitlines()]
    dirs = ["config", "experiments", "src", "exports", "figures", "paper", "data"]
    sources = {"run_all.py": sha(ROOT / "run_all.py")}
    for d in dirs:
        for p in (ROOT / d).rglob("*"):
            rel = p.relative_to(ROOT)
            if (set(rel.parts) & {"__pycache__", "generated", "raw", "rebuilt"}
                or not p.is_file() or p.suffix in {".pyc", ".log", ".aux"}
                or rel.as_posix() in {"paper/main.pdf","paper/ESM_1.pdf"}):
                continue
            sources[rel.as_posix()] = sha(p)
    sources["results/index.json"] = sha(RES / "index.json")
    identity = dict(level=args.level, scope=args.only if args.level==3 else "all",
                    configuration=cfg, sources=sources, python=sys.version,
                    platform=platform.platform(), pip_freeze=packages, threads=1,
                    machine=platform.machine(), workers=args.nproc)
    key = digest(identity)
    return dict(**identity, fingerprint=key, git_commit=git("rev-parse", "HEAD"),
                tracked_edits=git("diff", "--name-only", "HEAD").splitlines(),
                seeds={k:v["seed"] for k,v in cfg.items()}, command=sys.argv)


def execution(args):
    if not __debug__:
        raise RuntimeError("Do not use Python -O. Regression checks require assertions.")
    cfg = drivers.configuration()
    drivers.validate(cfg)
    verify_processed()
    manifest = provenance(cfg, args)
    index = archives()
    directory = workspace_name(RUNS,args.level,manifest["fingerprint"],args.force)
    work = RUNS / directory
    code = work / "entrega/codigo"
    rev = work / "replica"
    work.mkdir(parents=True, exist_ok=True)
    os.environ["MPLCONFIGDIR"] = str(RUNS / "mpl")
    os.environ["SMAP_EXPERIMENT"] = "microbiome"
    log = work / "manifest.json"
    prior = read(log) if log.exists() else {}
    manifest["steps"] = prior.get("steps", {})
    save(log, manifest)

    def stage(name, task, paths):
        prev = manifest["steps"].get(name, {})
        if not args.force and outputs_valid(prev):
            print(f"[{name}] verified cached outputs", flush=True)
            return
        info = dict(ok=False, started_utc=datetime.now(timezone.utc).isoformat(),
                    git_commit=manifest["git_commit"], fingerprint=manifest["fingerprint"])
        manifest["steps"][name] = info
        save(log, manifest)
        print(f"[{name}] start", flush=True)
        started = time.perf_counter()
        try:
            task()
            files = sorted(set(paths()))
            if not files:
                raise RuntimeError(f"Empty result from {name}")
            info["outputs"] = {p.relative_to(ROOT).as_posix():sha(p) for p in files}
            info["ok"] = True
        except Exception as e:
            info["failure"] = str(e)[-2000:]
            raise
        finally:
            info["wall_seconds"] = round(time.perf_counter() - started, 3)
            save(log, manifest)
            print(name, info["wall_seconds"], "s", "OK" if info["ok"] else "FAILED", flush=True)

    if args.level == 1:
        unpack(work, index)
    if args.level == 3 and args.only != "simulation":
        def download():
            if args.only=="all":
                cmd("data/download.py")
            else:
                for source in (["fujita"] if args.only=="microbiome" else ["ons","ribeiro"]):
                    cmd("data/download.py","--only",source)
        stage("download", download, lambda:[p for d in ("raw","rebuilt")
              for p in (ROOT/"data"/d).rglob("*") if p.is_file()])
        inputs = ROOT/"data/rebuilt"
        pins = stage_inputs(code)
        for n,expected in pins.items():
            if args.only=="microbiome" and n=="ear.csv":
                continue
            if args.only=="energy" and n!="ear.csv":
                continue
            if sha(inputs/n)!=expected:
                raise ValueError("Invalid rebuilt input: "+n)
            shutil.copyfile(inputs/n, code/n)
    else:
        stage_inputs(code)
    drivers.prepare(code, cfg, args.nproc)
    if args.level > 1:
        ref = reference()
        choices = drivers.TARGETS if args.only=="all" else [args.only]
        divergent = []
        for target in choices:
            def fit():
                drivers.run(code, target, args.level, args.nproc, ref)
                if not read(code / f"verification-{target}.json")["passed"]:
                    raise ValueError(f"{target} differs from reference. Inspect verification JSON.")
            def collected():
                yield code / f"verification-{target}.json"
                folders = {"energy":["energy_v2","ribeiro","../../replica/energia"],
                           "simulation":["simulation","simulation_bounded"],
                           "microbiome":["micro","short_check","comparadores/results","../../replica/ponte"]}
                for f in folders[target]:
                    for p in (code/f).resolve().rglob("*"):
                        if p.suffix in {".csv",".npz"}:
                            yield p
                if target=="microbiome":
                    yield from code.glob("*.csv")
            try:
                stage(target, fit, collected)
            except AssertionError as exc:
                if not str(exc).startswith("Archived CRPS diverged"):
                    raise
                divergent.append(target)
                print(str(exc), file=sys.stderr)
        if divergent:
            raise SystemExit("Failed equivalence for " + ", ".join(divergent) +
                             ". Inspect verification-*.json in " + str(code) +
                             ". The paper was not updated.")
    if args.level==1 or (args.level==3 and args.only=="all"):
        def tables():
            cmd("exports/generate.py",work,"--audit")
            report = check(rev, PAPER/"reference")
            save(work/"regression.json",report)
            for name in OUTPUTS:
                dst=PAPER/"generated"/name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(rev/name,dst)
        def table_files():
            yield work/"regression.json"
            yield rev/"result-fields.csv"
            for n in OUTPUTS:
                yield rev/n
                yield PAPER/"generated"/n
            for d in [code/"tables", rev/"diagnosticos",rev/"energia",rev/"ponte"]:
                yield from d.glob("*.csv")
        stage("tables",tables,table_files)
        if args.only!="tables":
            stage("figures",lambda:cmd("figures/build.py",work),
                  lambda:[work/"figures.json", *[p for p in (PAPER/"generated/figures").rglob("*") if p.is_file()],
                    *[p for d in ("figuras/dados","figures/data") for p in (rev/d).glob("*.csv")]])
        if args.only in ("all","paper"):
            stage("paper",lambda:cmd("paper/build.py",work),
                  lambda:[PAPER/"main.pdf",PAPER/"ESM_1.pdf",work/"typesetting.json"])
    save(RUNS / f"latest-{args.level}.json",{"directory":directory})
    print("Manifest:",log)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--level",type=int,choices=(1,2,3),required=True)
    cli.add_argument("--only",default="all",choices=("all","tables","figures","paper",*drivers.TARGETS))
    cli.add_argument("--nproc",type=int,default=10)
    cli.add_argument("--force",action="store_true",help="Repeat completed stages in this workspace")
    args=cli.parse_args()
    if args.nproc<1 or (args.only!="all" and (args.level==1)==(args.only in drivers.TARGETS)):
        cli.error("Use positive --nproc, level 1 with tables/figures/paper, or levels 2/3 with an experiment.")
    execution(args)
