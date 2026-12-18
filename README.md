# Local-likelihood S-maps for proportions

**Unit-interval autoregression, moving-average terms and empirical dynamic modelling**

Piero Ruzzi Ramalho and Diego Samuel Rodrigues  
University of Campinas · Computational and Applied Mathematics  
ARMA–EDM working draft for author review · 18 December 2026

[Read the manuscript](manuscript.pdf) · [Read Online Resource 1](supplement.pdf) · [Download the figure data and plotting code](figure-sources.zip?raw=true)

The paper asks how much state-dependent weighting contributes to probabilistic forecasts once calendar time and past forecast errors are available. It compares local and global models in simulations, transfer between microbial replicates and chronological forecasts of stored hydroelectric energy. Online Resource 1 contains the proofs, experimental details and the sensitivity analysis for the optional global penalty.

## Edit and build

The two source files at the repository root contain the complete text, LaTeX tables and numerical macros of each document. Edit [main.tex](main.tex) for the paper and [ESM_1.tex](ESM_1.tex) for its supplement. The paper uses [referencias.bib](referencias.bib), [sn-mathphys-ay.bst](sn-mathphys-ay.bst) and the three PDF figures below. The supplement builds independently.

    tectonic main.tex
    tectonic ESM_1.tex

The current PDF snapshots are named manuscript.pdf and supplement.pdf. A local build writes main.pdf and ESM_1.pdf. Refresh the snapshots when revising the text or artwork.

## Figures

| Figure | Current artwork | Content |
|---|---|---|
| 1 | [neighbourhood.pdf](neighbourhood.pdf) | Delay coordinates, state and time weights, and predictive distributions |
| 2 | [omitted.pdf](omitted.pdf) | Local forecasts against global AR and ARMA benchmarks in the constant-coefficient simulation |
| 3 | [micro_effects.pdf](micro_effects.pdf) | Median and interquartile range of within-series CRPS changes at three horizons |

The [figure source archive](figure-sources.zip) contains derived plotting data and Python code. Extract it before use. To update the manuscript, replace the three vector PDFs at the repository root and recompile. Keep the original filenames or update the corresponding graphics commands.

## History

The repository retains its original R6 name. The [previous R7 snapshot](https://github.com/PieroRamalho/Smap-COAM-R6/tree/b8835a71b1c8c8bcd3790b6eee534225ce09d954) focused on quantile grids. The older corpo.tex, secoes/, tabs/, figs/ and sn-jnl.cls files are retained for reference. The current documents do not load them. The full research archive and author notes are maintained separately.

