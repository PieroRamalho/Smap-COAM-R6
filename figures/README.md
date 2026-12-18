# Figure reproduction

Run `python run_all.py --level 1 --only figures` from the repository root. This prepares the numeric tables before drawing. The three graphics used by the reference paper are in `paper/generated/figures/original`. To also build the PDFs, omit `--only figures`.

The alternate design is taken from [7c8e6fe](https://github.com/PieroRamalho/Smap-COAM-R6/tree/7c8e6fe2d860db10a536060b2c501cd74f9bf008/figure-redesign). Its three revisions and three additional panels are in `paper/generated/figures/redesign`. Its numbering belongs to the alternative layout and does not change the main paper. [The column dictionary](DICIONARIO.md) describes intermediate CSVs.

[build.py](build.py) invokes [figures.py](figures.py), [coordinates.py](coordinates.py), [exportar.py](exportar.py) and [redesign.py](figure-redesign/redesign.py). It runs the energy and microbial exports in separate interpreters so they use the right settings. The 16 input tables consumed by the alternate renderer are compared with plot-reference.zip before plotting. Comparisons use exact column labels, row order and string values. Numeric comparisons allow 1e-10 relative and 1e-13 absolute error in plot coordinates only. Forecast score tests are separate and stricter. The PDF drawing check ignores the creation timestamp and the resulting change in the cross-reference offset. Different platforms can produce different embedded font or drawing streams.

After a run, the directory identified by `.runs/latest-1.json` holds `figures.json`, `replica/figuras/dados`, `replica/figures/data`, `replica/energia/contrasts.csv` and PNG previews. The redesign's original README describes the stand-alone directory layout. Here the driver passes `--data` and `--out` explicitly to avoid duplicating working data.
