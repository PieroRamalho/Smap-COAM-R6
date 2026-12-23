"""Check that both documents keep to the Springer Nature template."""
from hashlib import sha256
from pathlib import Path
import re

import pytest

PAPER = Path(__file__).resolve().parents[1] / "paper"
ENTRIES = {"main.tex": "artigo", "ESM_1.tex": "suplemento"}
# The template asks for the option referee (double spacing) during peer review.
CLASS = {"main.tex": r"\documentclass[pdflatex,referee,sn-basic]{sn-jnl}",
         "ESM_1.tex": r"\documentclass[pdflatex,sn-basic]{sn-jnl}"}


def source(entry):
    """Return an entry with the files it reads, without the reference list."""
    folder = PAPER / ENTRIES[entry]
    parts = [PAPER / entry, *sorted(folder.glob("*.tex")),
             *sorted((PAPER / "reference" / ENTRIES[entry]).glob("*.tex"))]
    return "\n".join(p.read_text(encoding="utf-8-sig") for p in parts)


def test_template_files_match_the_recorded_hashes():
    record = (PAPER / "springer/README.md").read_text(encoding="utf8")
    for name, digest in re.findall(r"\| (sn-\S+) \| ([0-9a-f]{64}) \|", record):
        assert sha256((PAPER / "springer" / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("entry", ENTRIES)
def test_class_and_front_matter(entry):
    text = source(entry)
    assert text.startswith(CLASS[entry])
    for command in ("title{", "author*[1]{", "email{", "affil*[1]{", "abstract{", "maketitle", "backmatter"):
        assert "\\" + command in text
    assert not re.search(r"\\(geometry|fontsize|resizebox|scalebox|vspace\*?|bottomrule|rm|bf|it)\b", text)
    assert r"\centering\small" not in text


@pytest.mark.parametrize("entry", ENTRIES)
def test_captions_have_no_final_stop(entry):
    text = source(entry)
    for match in re.finditer(r"\\caption\{", text):
        depth, end = 1, match.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[end], 0) if text[end - 1] != "\\" else 0
            end += 1
        assert not text[match.end():end - 1].rstrip().endswith(".")


def test_journal_requirements():
    """Requirements read on the submission page of the journal on 23 December 2026."""
    text = source("main.tex")
    keywords = re.search(r"\\keywords\{([^}]*)\}", text)[1]
    assert 4 <= len(keywords.split(",")) <= 6
    assert r"\pacs[MSC Classification" in text
    assert r"\section*{Statements and Declarations}" in text
    assert r"\subsubsection" not in text
    # The text block of the class is 31 pc wide, and figures may have at most 119 mm.
    widths = [float(w) for w in re.findall(r"width=([.\d]+)\\linewidth\]\{Fig", text)]
    assert len(widths) == 3 and max(widths) * 31 * 12 * 25.4 / 72.27 <= 119
    for orcid in ("0009-0001-5410-3561", "0000-0002-0016-1715"):
        assert text.count(orcid) == 2  # the link and the printed number


def test_declarations_follow_the_template():
    text = (PAPER / "artigo/declarations.tex").read_text(encoding="utf8")
    headings = re.findall(r"\\paragraph\{([^}]*)\.\}", text)
    for item in ("Funding", "Competing interests", "Ethics approval", "Materials availability",
                 "Data availability", "Code availability", "Author contributions"):
        assert item in headings


def test_short_author_lists_are_complete():
    """The list names every author up to five. Longer lists keep three names and et al."""
    text = (PAPER / "artigo/references.tex").read_text(encoding="utf8")
    entries = re.findall(r"\\bibitem\[\{(.*?)\((\d{4})\)(.*?)\}\]\{(\w+)\}\s*(.*?)(?=\\bibitem|\\end\{the)", text, re.S)
    assert len(entries) == text.count("\\bibitem[")
    for _, _, authors, key, entry in entries:
        shortened = "et~al (" in entry
        assert shortened == (len(re.split(r",\s+and\s+|\s+and\s+|,\s+", authors.strip())) > 5 and bool(authors)), key


@pytest.mark.parametrize("path", ("artigo/references.tex", "ESM_1.tex"))
def test_journal_titles_are_abbreviated(path):
    text = (PAPER / path).read_text(encoding="utf8")
    references = " ".join(text[text.index(r"\begin{thebibliography}"):].split())
    assert not re.search(r"\b(?:Journal of|Annals of|Quarterly|Mathematics of|International Journal)\b", references)
