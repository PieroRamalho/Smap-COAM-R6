"""Flatten a modular, verified paper build into an editable Overleaf project."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

WORKSPACE = Path(__file__).resolve().parents[1]
BUILD = WORKSPACE / ".runs"
ROOTS = {"main.tex": "artigo", "ESM_1.tex": "suplemento"}
FIGURES = {"micro_effects.pdf", "neighbourhood.pdf", "omitted.pdf"}
INPUT = re.compile(r"\\(?:input[ \t]*\{([^}]+)\}|tablefile[ \t]+([-\w]+\.tex))")
GRAPHIC = re.compile(r"(\\includegraphics(?:\[[^\]]*\])?\{)([^}]+)(\})")
ALIAS = re.compile(r"(?m)^\\makeatletter\\let\\tablefile\\@@input\\makeatother[ \t]*\n")
README = """# Local-likelihood S-maps for proportions

Piero Ruzzi Ramalho and Diego Samuel Rodrigues

Working draft for author review. The two editable LaTeX files include the text, generated values, tables and formatted references. Each file compiles independently.

Select main.tex as the main document for the article or ESM_1.tex for Online Resource 1. Use XeLaTeX in Overleaf. Keep the three figure files next to main.tex.

- delta-neighbourhood.pdf
- delta-omitted.pdf
- delta-micro_effects.pdf

To compile locally, run latexmk -xelatex main.tex and latexmk -xelatex ESM_1.tex. Neither document needs BibTeX. The numerical workflow is maintained separately in the Smap-COAM-R6 research repository.
"""


def require(test, message):
    if not test:
        raise ValueError(message)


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
        text = sources[name].read_text(encoding="utf-8-sig")
        text = INPUT.sub(insert, text)
        stack.pop()
        return text

    def graphic(match):
        filename = match.group(2)
        require(filename in FIGURES, f"Unexpected graphic {filename}")
        path = paper/"generated"/"figures"/"original"/filename
        data = path.read_bytes()
        require(data.startswith(b"%PDF-"), f"Invalid figure {filename}")
        renamed = "delta-" + filename
        assets[renamed] = data
        return match.group(1) + renamed + match.group(3)

    body = ALIAS.sub("", expand(entry))
    body = GRAPHIC.sub(graphic, body)
    require(body.startswith(r"\documentclass") and body.rstrip().endswith(r"\end{document}"),
            f"Expected a complete document in {entry}")
    require(not re.search(r"\\(?:tablefile|input|include|bibliography|addbibresource)\b", body),
            f"Unresolved dependency in {entry}")
    require(set(sources) == used, f"Unreferenced TeX sources in {entry}: {sorted(set(sources)-used)}")
    print(f"{entry} includes all {len(used)} source files.")
    return (body.rstrip() + "\n").encode("utf8")


def write_package(paper, out, target):
    assets = {"README.md": README.encode("utf8")}
    for entry, section in ROOTS.items():
        assets[entry] = consolidate(paper, entry, section, assets)
    expected = {*ROOTS, "README.md", *("delta-" + n for n in FIGURES)}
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
    cli.add_argument("--out", type=Path, default=BUILD/"overleaf-delta")
    cli.add_argument("--zip", type=Path, default=BUILD/"ARMA-EDM-delta-LaTeX.zip")
    args = cli.parse_args()
    write_package(args.paper.resolve(), args.out.resolve(), args.zip.resolve())
