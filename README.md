# When quantile grids reverse forecast rankings in zero-inflated beta models

Piero Ruzzi Ramalho and Diego Samuel Rodrigues  
University of Campinas · Computational and Applied Mathematics  
R6 working draft for author review

## Documents

| File | Output |
|---|---|
| [main.tex](main.tex) | Manuscript in the Springer class |
| [ESM_1.tex](ESM_1.tex) | Online Resource 1, with additional proofs, numerical checks and experimental protocols |

## Editing and compilation

Select pdfLaTeX in Overleaf. Set the main document to the desired entry above and recompile. Both documents use BibTeX and share [referencias.bib](referencias.bib). For a local build, run these commands from the project root.

    latexmk -pdf main.tex
    latexmk -pdf ESM_1.tex

The manuscript reads [corpo.tex](corpo.tex) for the section order. Both documents load text from [secoes/](secoes/), tables from [tabs/](tabs/) and figures from [figs/](figs/). Keep these directories at the project root.

The research archive for Online Resource 2 is maintained separately.
