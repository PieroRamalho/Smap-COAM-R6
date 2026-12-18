from pathlib import Path
import json
import sys
import subprocess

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


def test_overleaf_uses_current_figures():
    from verification.pack_overleaf import consolidate
    assets={}
    text=consolidate(ROOT/"paper","main.tex","artigo",assets)
    for stem in STEMS:
        name=f"delta-{stem}.pdf"
        assert name.encode() in text
        assert assets[name]==(ROOT/f"paper/generated/figures/classic/{stem}.pdf").read_bytes()


def test_paper_gate():
    for fn in ("main","ESM_1"):
        path=ROOT/f"paper/{fn}.pdf"
        assert path.is_file() and path.read_bytes().startswith(b"%PDF-")
