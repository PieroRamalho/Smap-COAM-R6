# Local-likelihood S-maps for proportions

**Unit-interval autoregression, moving-average terms and empirical dynamic modelling**

Piero Ruzzi Ramalho and Diego Samuel Rodrigues  
University of Campinas · Computational and Applied Mathematics  
ARMA–EDM revised draft for author review · 18 December 2026

[Read the manuscript](manuscript.pdf) · [Read Online Resource 1](supplement.pdf) · [Download the figure data and plotting code](figure-sources.zip?raw=true)

The paper asks how much state-dependent weighting contributes to probabilistic forecasts once calendar time and past forecast errors are available. It compares local and global models in simulations, transfer between microbial replicates and chronological forecasts of stored hydroelectric energy. Online Resource 1 contains the proofs, experimental details and the sensitivity analysis for the optional global penalty.

## What changed in this revision

The manuscript now describes the forecasting algorithm in six steps and reports replicate resampling ranges for the microbial contrasts. The analysis compares boundary conventions, tests the sensitivity of the storage forecasts to four validation years and a pooled window, and examines the influence of individual simulation panels. The supplement reports the matched comparisons and numerical checks in Tables S5 and S7 and Section S13. The [first ARMA–EDM snapshot](https://github.com/PieroRamalho/Smap-COAM-R6/tree/fd76b007fa1e5a65d3ec6b47fb477484858367d9) is preserved in the repository history.

## Edit and build

The two source files at the repository root contain the complete text, LaTeX tables and numerical macros of each document. Edit [main.tex](main.tex) for the paper and [ESM_1.tex](ESM_1.tex) for its supplement. The paper uses the three PDF figures below. Its formatted references are embedded in main.tex in alphabetical order. The editable [BibTeX records](referencias.bib) and the original [Springer bibliography style](sn-mathphys-ay.bst) are included for reuse. Keep the embedded entries in sync when editing the bibliography. The supplement builds independently.

    tectonic main.tex
    tectonic ESM_1.tex

The current PDF snapshots are named manuscript.pdf and supplement.pdf. A local build writes main.pdf and ESM_1.pdf. Refresh the snapshots when revising the text or artwork.

## Figures

| Figure | Artwork | Content |
|---|---|---|
| 1 | [models.pdf](models.pdf) | The eight search menus as the vertices of a cube: calendar, state and residual options |
| 2 | [neighbourhood.pdf](neighbourhood.pdf) | Delay coordinates, state and calendar weights, predictive distributions and the jump at zero |
| 3 | [omitted.pdf](omitted.pdf) | Local forecasts against global AR and ARMA benchmarks in the constant-coefficient simulation |
| 4 | [micro_effects.pdf](micro_effects.pdf) | Within-series CRPS changes grouped by component, with every series and the win counts |
| 5 | [energy.pdf](energy.pdf) | Stored energy relative to the global AR, and the daily search under other validation windows |
| S1 | [support.pdf](support.pdf) | Kish size over the state localisation (Online Resource 1) |

The plotting code and plot-ready data are in [figure-redesign](figure-redesign). The earlier
artwork and its data remain in [figure-sources.zip](figure-sources.zip). To update the manuscript,
replace the vector PDFs at the repository root and recompile.

## History

The repository retains its original R6 name. The [previous R7 snapshot](https://github.com/PieroRamalho/Smap-COAM-R6/tree/b8835a71b1c8c8bcd3790b6eee534225ce09d954) focused on quantile grids. The older corpo.tex, secoes/, tabs/, figs/ and sn-jnl.cls files are retained for reference. The current documents do not load them. The full research archive and author notes are maintained separately.

