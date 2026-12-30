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

# Use the same asset names in the local TeX build and the standalone package.
SPRINGER = ("sn-jnl.cls", "sn-basic.bst")
FIGURES = {
    "Fig1.pdf": "neighbourhood.pdf",
    "Fig2.pdf": "omitted.pdf",
    "Fig3.pdf": "micro_effects.pdf",
}
LOG_ERROR = re.compile(
    r"Overfull\s+\\[hv]box\b|undefined (?:references|citations)|"
    r"(?:Citation|Reference) .*?undefined|Missing character|multiply[- ]defined|"
    r"Rerun to get cross-references right|^!\s",
    re.I | re.M,
)


def publication_text(source):
    """Preserve verified numeric fragments while updating two terms and the layout of archival prose."""
    text = source.read_text(encoding="utf-8-sig")
    if source.name == "bridge.tex":
        text = text.replace("validation calendar", "validation schedule")
        text = text.replace("calendar-only fits", "time-only fits")
    if source.name in ("bridge.tex", "years_full.tex"):
        # The class centres tables, and the template has three levels of headings.
        text = text.replace(r"\begin{table}[htbp]\centering", r"\begin{table}[htbp]")
        text = re.sub(r"\\paragraph\{([^}]*)\.\}", r"\\subsection{\1}", text)
    if source.name == "presence.tex":
        text = text.replace("&Range&W", r"&95\% interval&W")
    return text


def publication_assets(paper):
    files = {name: paper/"springer"/name for name in SPRINGER}
    files.update({name: paper/"generated"/"figures"/"classic"/source
                  for name, source in FIGURES.items()})
    return files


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
                    (out/f.name).write_text(publication_text(f), encoding="utf8", newline="\n")
            for filename, source in publication_assets(PAPER).items():
                shutil.copyfile(source, out/filename)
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
                    if (out/(doc+".log")).is_file():
                        shutil.copyfile(out/(doc+".log"), work/(doc+".log"))
                    raise RuntimeError(transcript[-1900:])
            log=(out/(doc+".log")).read_text(encoding="utf8",errors="replace")
            (work/(doc+".log")).write_text(log,encoding="utf8")
            issue = LOG_ERROR.search(log)
            if issue:
                line = log[issue.start():].splitlines()[0]
                raise ValueError(f"{line}. Inspect {work/doc}.log before publishing.")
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
