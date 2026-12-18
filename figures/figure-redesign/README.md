# Redesigned figures

For this checkout, run `python run_all.py --level 1 --only figures` at the repository root. See the [workflow](../README.md) and the [column definitions](../DICIONARIO.md). The instructions below describe the original stand-alone layout at commit 7c8e6fe. Input CSVs here are regenerated in the workspace.

Plotting code and plot-ready data for the figures of *Local-likelihood S-maps for proportions*
(revision of 18 December 2026). No model is refitted: every value comes from the CSV files in
`data/`, which were exported with the ARMA–EDM analysis. `data/figuras/dados/DICIONARIO.md`
describes the columns (in Portuguese).

    python redesign.py            # writes output/*.pdf and output/*.png
    python redesign.py --only cube,energy

Requirements: Python 3 with NumPy, pandas and Matplotlib. The figures use the article's typeface,
Latin Modern Roman, converted to TrueType in `fonts/` (from the GUST Font License originals with
`fonts/otf2ttf.py`) so that the PDFs embed it as Type 42. Each figure is drawn at its printed width,
156 mm, so the font sizes in the code are the sizes on the page.

| Output | Article | Content |
|---|---|---|
| models.pdf | Fig. 1 | The eight search menus as the vertices of a cube |
| neighbourhood.pdf | Fig. 2 | One measured microbial forecast |
| omitted.pdf | Fig. 3 | Law M against the global AR and ARMA |
| micro_effects.pdf | Fig. 4 | Microbial contrasts grouped by component |
| energy.pdf | Fig. 5 | Stored energy relative to G, and validation windows |
| support.pdf | Fig. S1 | Kish size over θ |

Colour roles are fixed across figures: grey for the global fit, orange for calendar weights, blue
for state weights, dark blue for both, green for the residual (MA) input. Open markers add the MA
input. Orange, blue and green pass a colour-vision-deficiency and 3:1 contrast check; every
distinction is also carried by shape, line style or a label.

The microbial data derive from Fujita et al. (2022), https://doi.org/10.6084/m9.figshare.20653440.v1,
licensed CC BY 4.0. The stored-energy data come from the Brazilian grid operator (ONS).
