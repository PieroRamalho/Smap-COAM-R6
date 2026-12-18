"""Compile both documents only after the result-fragment gate passes."""
import json
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

PAPER = Path(__file__).resolve().parent
sys.path.insert(0, str(PAPER.parent))
from exports.lineage import check


def compile_documents(work):
    check(PAPER/"generated", PAPER/"reference")
    engine = os.getenv("SMAP_TEX") or ("tectonic" if shutil.which("tectonic") else "xelatex")
    if engine not in ("tectonic","xelatex") or not shutil.which(engine):
        raise RuntimeError("Install Tectonic or XeLaTeX (see REPRODUCE.md).")
    report={"engine":engine, "documents":{}}
    with TemporaryDirectory(dir=work) as tmp:
        d=Path(tmp)
        for folder,doc in [("artigo","main"), ("suplemento","ESM_1")]:
            out=d/folder
            out.mkdir()
            for folder_path in (PAPER/folder, PAPER/"generated"/folder):
                for f in folder_path.glob("*.tex"):
                    shutil.copyfile(f,out/f.name)
            for f in (PAPER/"generated/figures/original").glob("*.pdf"):
                shutil.copyfile(f,out/f.name)
            shutil.copyfile(PAPER/(doc+".tex"),out/(doc+".tex"))
            if engine=="tectonic":
                flags=["--keep-logs"]+(["--only-cached"] if os.getenv("SMAP_TECTONIC_CACHED")=="1" else [])
                commands=[[engine,*flags,doc+".tex"]]
            else:
                commands=[[engine,"-no-shell-escape","-interaction=nonstopmode","-halt-on-error",doc+".tex"]]*3
            for command in commands:
                res=subprocess.run(command,cwd=out,capture_output=True,text=True,errors="replace")
                transcript=res.stdout+res.stderr
                (work/(doc+".console.txt")).write_text(transcript,encoding="utf8")
                if res.returncode:
                    raise RuntimeError(transcript[-1900:])
            log=(out/(doc+".log")).read_text(encoding="utf8",errors="replace")
            (work/(doc+".log")).write_text(log,encoding="utf8")
            if re.search(r"undefined references|undefined citations|Citation .* undefined|Missing character|multiply defined|Overfull \\hbox",log,re.I):
                raise ValueError(f"Inspect {work/doc}.log before publishing.")
            f=out/(doc+".pdf")
            pages=len(re.findall(rb"/Type\s*/Page\b",f.read_bytes()))
            info={"bytes":f.stat().st_size,"pages":pages or None}
            if shutil.which("pdfinfo"):
                raw=subprocess.check_output(["pdfinfo",str(f)],text=True,errors="replace")
                found=re.search(r"Pages:\s*(\d+)",raw)
                if found:info["pages"]=int(found[1])
            report["documents"][doc]=info
        for folder,doc in [("artigo","main"), ("suplemento","ESM_1")]:
            shutil.copyfile(d/folder/(doc+".pdf"),PAPER/(doc+".pdf"))
    print(report)
    (work/"typesetting.json").write_text(json.dumps(report,indent=2),encoding="utf8")


if __name__=="__main__":
    compile_documents(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else PAPER/"generated")
