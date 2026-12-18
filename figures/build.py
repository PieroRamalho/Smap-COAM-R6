"""Recompute the plotted data, then render the main and separate redesign panels."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile

import pandas as pd

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent / "paper"
STEMS = ("neighbourhood", "omitted", "micro_effects")
REDESIGN = (*STEMS, "support", "energy", "models")


def drawing(path):
    # Matplotlib timestamps are deliberately excluded. All drawing streams count.
    content = path.read_bytes()
    if not content.startswith(b"%PDF-") or b"%%EOF" not in content[-64:]:
        raise ValueError(path)
    normalized = re.sub(rb"/CreationDate \(D:[^)]*\)", b"", content)
    # A different timestamp length changes the byte offset of the xref table.
    return hashlib.sha256(re.sub(rb"startxref\s+\d+", b"", normalized)).hexdigest()


def coordinates(rev):
    frozen = json.loads((HERE / "plot-hashes.json").read_text(encoding="utf8"))
    checks = {}
    with ZipFile(HERE / "plot-reference.zip") as z:
        if set(z.namelist()) != set(frozen):
            raise ValueError("Figure inventory changed")
        for name, h in frozen.items():
            ref = z.read(name).replace(b"\r\n", b"\n")
            if hashlib.sha256(ref).hexdigest() != h:
                raise ValueError("Invalid plot baseline: " + name)
            actual = (rev / name).read_bytes().replace(b"\r\n", b"\n")
            if actual != ref:
                from io import BytesIO
                a,b = [pd.read_csv(BytesIO(x),float_precision="round_trip") for x in (ref,actual)]
                pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-10,atol=1e-13,obj=name)
            checks[name] = {"byte_equal_lf":actual==ref, "sha256":hashlib.sha256(actual).hexdigest()}
    return checks


def build(work):
    rev, code = work/"replica", work/"entrega/codigo"
    for d in [code.parent/"artigo", rev/"figuras",rev/"figures"]:
        d.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,SMAP_EXPERIMENT="microbiome",SOURCE_DATE_EPOCH="1797552000",
               MPLBACKEND="Agg",PYTHONHASHSEED="0")

    def run(path,*args):
        subprocess.run([sys.executable,"-B","-X","utf8",str(path),*map(str,args)],check=True,
                       cwd=path.parent,env=env)
    for src,dst in [("figures",code),("coordinates",rev/"figures"),("exportar",rev/"figuras")]:
        program=dst/(src+".py")
        shutil.copyfile(HERE/program.name,program)
        run(program)
    evidence = {"data":coordinates(rev),"original":{},"classic":{},"redesign":{}}
    # Only use the freshly exported coordinates after checking them against the archive.
    run(HERE/"classic.py",rev,rev/"classic")
    for stem in STEMS:
        f=code.parent/"artigo"/(stem+".pdf")
        ref=PAPER/"reference/artigo"/f.name
        evidence["classic"][stem]=drawing(rev/"classic"/f.name)
        evidence["original"][stem]={"pdf_stream_match":drawing(f)==drawing(ref),
                                    "sha256_no_date":drawing(f)}
    run(HERE/"figure-redesign/redesign.py","--data",rev/"figuras/dados","--out",rev/"redesign")
    for stem in REDESIGN:
        evidence["redesign"][stem]=drawing(rev/"redesign"/(stem+".pdf"))
    for folder,stems,out in [(code.parent/"artigo",STEMS,"original"),
                             (rev/"classic",STEMS,"classic"),
                             (rev/"redesign",REDESIGN,"redesign")]:
        target=PAPER/"generated/figures"/out
        target.mkdir(parents=True,exist_ok=True)
        for stem in stems:
            shutil.copyfile(folder/(stem+".pdf"),target/(stem+".pdf"))
    (work/"figures.json").write_text(json.dumps(evidence,indent=2),encoding="utf8")
    for name,entry in evidence["original"].items():
        if not entry["pdf_stream_match"]:
            print(f"REVIEW {name}: PDF stream differs. Plot coordinates passed. See figures.json.")
    print(f"Checked {len(evidence['data'])} plot inputs. Created 3 manuscript, 3 original and 6 alternate figures.")


if __name__=="__main__":
    build(Path(sys.argv[1]).resolve())
