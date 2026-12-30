"""Flatten a modular, verified paper build into an editable Overleaf project."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

WORKSPACE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKSPACE))
from paper.build import FIGURES, SPRINGER, publication_assets, publication_text

BUILD = WORKSPACE / ".runs"
ROOTS = {"main.tex": "artigo", "ESM_1.tex": "suplemento"}
INPUT = re.compile(r"\\(?:input[ \t]*\{([^}]+)\}|tablefile[ \t]+([-\w]+\.tex))")
GRAPHIC = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
ALIAS = re.compile(r"(?m)^\\makeatletter\\let\\tablefile\\@@input\\makeatother[ \t]*\n")
# Both files use the options of the template example with the author-year style.
CLASS = r"\documentclass[pdflatex,sn-basic]{sn-jnl}"
VALUE = re.compile(r"(?m)^\\newcommand\{\\([A-Za-z]+)\}\{(.+)\}\n")
README = """# Local-likelihood S-maps for proportions

Piero Ruzzi Ramalho and Diego Samuel Rodrigues

Working draft for author review. The two editable LaTeX files include the text, generated values, tables and formatted references. Each file compiles independently.

In Overleaf, select pdfLaTeX and set main.tex as the main document for the article. Select ESM_1.tex to compile Online Resource 1 separately. Keep the Springer Nature class sn-jnl.cls, its author–year style sn-basic.bst and the three PDF figures in the same directory as the source files.

Fig1.pdf shows a measured microbial forecast. Fig2.pdf compares two local forecasts with global AR and ARMA benchmarks. Fig3.pdf shows the distribution of changes in forecast scores across microbial series.

The figures were drawn with Python and Matplotlib. The Smap-COAM-R6 research repository contains the plotting scripts and numerical workflow. To compile this package locally, run latexmk -pdf main.tex and latexmk -pdf ESM_1.tex. Both files have the single spacing of the template example. The second line of each file holds the same class with the option referee, which gives the double spacing that the template manual mentions for peer review. The numerical results appear as plain numbers in the two files. In the repository they are macros generated from the results. The references are embedded in the two documents. The file references.bib contains the cited records for future edits. Neither document needs BibTeX.
"""


def require(test, message):
    if not test:
        raise ValueError(message)


def inline_values(body):
    """Write the generated values in the text, so that the file has no macros of its own."""
    values = dict(VALUE.findall(body))
    require(len(values) == len(VALUE.findall(body)), "Repeated value macros")
    body = VALUE.sub("", body)

    def write(match):
        name, empty, space = match.groups()
        if name not in values:
            return match[0]
        require(body[match.start() - 1] not in "^_", f"Value {name} used as a bare exponent")
        # TeX drops the blanks after a control word, but not after the pair of braces.
        return values[name] + (space if empty else "")

    body = re.sub(r"\\([A-Za-z]+)(\{\})?([ \t]*\n?[ \t]*)", write, body)
    require(not re.search(r"\\(?:" + "|".join(map(re.escape, values)) + r")(?![A-Za-z])", body),
            "Values left as macros")
    return body


def consolidate(paper, entry, section, assets):
    sources = {entry: paper/entry}
    for folder in (paper/section, paper/"generated"/section):
        require(folder.is_dir(), f"Missing folder {folder}. Build the paper first.")
        for path in sorted(folder.glob("*.tex")):
            require(path.name not in sources, f"Multiple sources named {path.name}")
            sources[path.name] = path
    used = set()
    stack = []

    def insert(match):
        filename = match.group(1) or match.group(2)
        name = filename if filename.endswith(".tex") else filename + ".tex"
        # Keep the final empty paragraph, especially before the bibliography's
        # change of font size. The calling line already supplies one newline.
        return expand(name).removesuffix("\n")

    def expand(name):
        require(name in sources, f"Missing {name} in {entry}, referenced from {stack}")
        require(name not in stack, f"Recursive input in {entry}, {stack} -> {name}")
        stack.append(name)
        used.add(name)
        text = publication_text(sources[name])
        text = INPUT.sub(insert, text)
        stack.pop()
        return text

    body = inline_values(ALIAS.sub("", expand(entry)))
    paths = publication_assets(paper)
    for filename in GRAPHIC.findall(body):
        require(filename in FIGURES, f"Unexpected graphic {filename}")
        data = paths[filename].read_bytes()
        require(data.startswith(b"%PDF-"), f"Invalid figure {filename}")
        assets[filename] = data

    require(body.startswith(CLASS) and body.rstrip().endswith(r"\end{document}"),
            f"Expected a complete Springer Nature document in {entry}")
    require(not re.search(r"\\(?:tablefile|input|include|bibliography|addbibresource)\b", body),
            f"Unresolved dependency in {entry}")
    require(set(sources) == used, f"Unreferenced TeX sources in {entry}: {sorted(set(sources)-used)}")
    print(f"{entry} includes all {len(used)} source files.")
    return (body.rstrip() + "\n").encode("utf8")


def write_package(paper, out, target):
    assets = {"README.md": README.encode("utf8")}
    paths = publication_assets(paper)
    for name in SPRINGER:
        assets[name] = paths[name].read_bytes()
    for entry, section in ROOTS.items():
        assets[entry] = consolidate(paper, entry, section, assets)
    refs = {}
    for bib in sorted((paper/"artigo").glob("*.bib")):
        entries = re.split(r"(?m)(?=^@\w+\s*\{)", bib.read_text(encoding="utf8"))
        for entry in entries:
            if not entry.strip() or entry.lstrip().startswith("%"):
                continue
            header = re.match(r"@\w+\s*\{\s*([^,]+),", entry)
            require(header is not None, f"Unexpected record in {bib.name}")
            key = header.group(1).strip()
            require(key not in refs, f"Duplicate reference {key}")
            refs[key] = entry.strip()
    text = "\n".join(assets[name].decode("utf8") for name in ROOTS)
    used = set(re.findall(r"\\bibitem\[[^\]]*\]\s*\{([^}]+)\}", text))
    require(used and len(used) == text.count(r"\bibitem"), "Check embedded references")
    require(used <= refs.keys(), f"Missing BibTeX entries {used - refs.keys()}")
    assets["references.bib"] = ("\n\n".join(refs[k] for k in sorted(used)) + "\n").encode("utf8")
    expected = {*ROOTS, "README.md", "references.bib", *SPRINGER, *FIGURES}
    require(set(assets) == expected, f"Missing package members {expected-set(assets)}")
    out.mkdir(parents=True, exist_ok=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        draft = Path(tmp)/target.name
        with ZipFile(draft, "w", compression=ZIP_DEFLATED) as bundle:
            for name, data in sorted(assets.items()):
                info = ZipInfo(name, (2026, 12, 18, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                bundle.writestr(info, data, compress_type=ZIP_DEFLATED)
        with ZipFile(draft) as bundle:
            require(set(bundle.namelist()) == expected and bundle.testzip() is None,
                    "The package failed its integrity check")
            for name, data in assets.items():
                require(bundle.read(name) == data, name)
        for name, data in sorted(assets.items()):
            (out/name).write_bytes(data)
        draft.replace(target)
    digests = {name: hashlib.sha256(data).hexdigest() for name, data in assets.items()}
    require(all(hashlib.sha256((out/name).read_bytes()).hexdigest() == sha
                for name, sha in digests.items()), "File verification failed")
    print(json.dumps(dict(zip=target.name, sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                          files=digests), indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--paper", type=Path, default=WORKSPACE/"paper")
    cli.add_argument("--out", type=Path, default=BUILD/"overleaf-springer")
    cli.add_argument("--zip", type=Path, default=BUILD/"ARMA-EDM-Springer-LaTeX.zip")
    args = cli.parse_args()
    write_package(args.paper.resolve(), args.out.resolve(), args.zip.resolve())
