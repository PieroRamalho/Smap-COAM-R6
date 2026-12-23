from pathlib import Path
import json
import re
import sys
import subprocess
from zipfile import ZipFile

import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from figures.build import STEMS, REDESIGN, drawing, coordinates
from run_all import latest


def test_rendered_figures_and_inputs():
    try:
        work=latest(1)
        if not (work/"figures.json").is_file():
            raise FileNotFoundError
    except FileNotFoundError:
        subprocess.run([sys.executable,"run_all.py","--level","1"],check=True,cwd=ROOT)
        work=latest(1)
    info=json.loads((work/"figures.json").read_text(encoding="utf8"))
    assert coordinates(work/"replica")==info["data"]
    assert len(info["data"])==16
    for stem in STEMS:
        current=drawing(ROOT/f"paper/generated/figures/classic/{stem}.pdf")
        assert current==info["classic"][stem]
        if sys.platform=="win32":
            assert current==drawing(ROOT/f"paper/current/{stem}.pdf")
        value=drawing(ROOT/f"paper/generated/figures/original/{stem}.pdf")
        assert value==info["original"][stem]["sha256_no_date"]
        if sys.platform=="win32":
            assert value==drawing(ROOT/f"paper/reference/artigo/{stem}.pdf")
    for stem in REDESIGN:
        assert drawing(ROOT/f"paper/generated/figures/redesign/{stem}.pdf")==info["redesign"][stem]


def test_overleaf_uses_current_figures(tmp_path):
    from verification.pack_overleaf import write_package
    from paper.build import publication_assets
    paper = ROOT/"paper"
    archive = tmp_path/"springer.zip"
    output = tmp_path/"source"
    write_package(paper, output, archive)
    templates = {"sn-jnl.cls", "sn-basic.bst"}
    names = [f"Fig{i}.pdf" for i in range(1, 4)]
    assets = publication_assets(paper)
    with ZipFile(archive) as z:
        assert set(z.namelist()) == {"main.tex", "ESM_1.tex", "README.md", "references.bib", *templates, *names}
        for name in z.namelist():
            assert (output/name).read_bytes() == z.read(name)
        for name in templates:
            assert z.read(name) == (paper/"springer"/name).read_bytes() == assets[name].read_bytes()
        for name, stem in zip(names, STEMS, strict=True):
            assert z.read(name) == (paper/"generated/figures/classic"/f"{stem}.pdf").read_bytes()
            assert z.read(name) == assets[name].read_bytes()
        main = z.read("main.tex").decode("utf8")
        assert re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", main) == names
        assert r"\begin{thebibliography}" in main
        records = z.read("references.bib").decode("utf8")
        keys = re.findall(r"(?m)^@\w+\s*\{\s*([^,]+),", records)
        assert len(keys) == len(set(keys)) == 47
        documents = (main, z.read("ESM_1.tex").decode("utf8"))
        used = set()
        for text in documents:
            bibitems = set(re.findall(r"\\bibitem\[[^\]]*\]\s*\{([^}]+)\}", text))
            citations = re.findall(r"\\cite\w*(?:\[[^\]]*\])*\{([^}]+)\}", text)
            assert {k.strip() for group in citations for k in group.split(",")} == bibitems
            used.update(bibitems)
            assert re.match(r"\\documentclass\[pdflatex,(?:referee,)?sn-basic\]\{sn-jnl\}", text)
            assert not re.search(r"\\(?:input|tablefile|include|bibliography|addbibresource)\b", text)
        assert used == set(keys)


def test_typesetting_gate():
    from paper.build import LOG_ERROR
    for warning in (r"Overfull \hbox (1.2pt too wide) in paragraph at lines 35--36",
                    r"Overfull \vbox (2pt too high) has occurred while \output is active",
                    "Package natbib Warning: Citation 'foo' on page 1 undefined",
                    "LaTeX Warning: There were undefined references.",
                    "Missing character: There is no x in font foo!",
                    "! LaTeX Error: File 'sn-jnl.cls' not found."):
        assert LOG_ERROR.search(warning)
    assert not LOG_ERROR.search(r"Underfull \hbox (badness 1304) in paragraph")


def test_paper_gate():
    for fn in ("main","ESM_1"):
        path=ROOT/f"paper/{fn}.pdf"
        assert path.is_file() and path.read_bytes().startswith(b"%PDF-")


def test_manuscript_figures_use_an_arial_compatible_face():
    """The journal asks for Helvetica or Arial. No other face may enter the three figures."""
    from figures.classic import FONT
    if FONT == "DejaVu Sans":
        pytest.skip("Neither Arial nor Liberation Sans is installed")
    name = FONT.replace(" ", "").encode()
    for stem in STEMS:
        content = (ROOT/f"paper/generated/figures/classic/{stem}.pdf").read_bytes()
        faces = {f.split(b"+")[-1] for f in re.findall(rb"/BaseFont /([A-Za-z0-9+\-]+)", content)}
        assert faces and all(f.startswith(name) for f in faces)
