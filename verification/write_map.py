"""Build the reader's field index from the checked TeX fragments and their lineage."""
from pathlib import Path
import sys
import re

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from exports.lineage import trace, TABLES, MACROS

ABSTRACT={
    'numberASV':'Number of microbial series',
    'gainStateMAOne':'State gain at one day, with a past error',
}
LOCATIONS=dict(zip(TABLES,[*map(str,range(3,11)),*[f"S{n}" for n in range(1,18)]],strict=True))


def render():
    items=list(trace(ROOT/"paper/reference"))
    fields={k:(f,v,w,p) for f,k,v,w,p in items if k in MACROS}
    abstract=(ROOT/'paper/artigo/abstract.tex').read_text(encoding="utf8")
    assert set(re.findall(r'\\([a-zA-Z]+)',abstract)) & set(MACROS)==set(ABSTRACT)
    rows=["""# From a reported result to the calculation

This revision retains the plot data and 19 result fragments from
[bd7a991](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d).
See the [signed-gap protocol](protocol/DELTA-2026-12-18.md).
The parallel redesign is listed separately. The setup and commands are in
[REPRODUCE.md](REPRODUCE.md).

All data inputs below are relative to the current run's `entrega/codigo/`
unless the path begins with `replica/`, which is relative to the run root.
Use `.runs/latest-1.json` to locate the run. Table and macro outputs below
are relative to `paper/generated/`. Each reference file with the same name
lives in `paper/reference/`. The supplement uses the same set of commands
as the article. The bootstrap intervals condition on stored forecasts.
See the [unit conventions and exceptions](verification/exceptions.md).
A positive signed comparison indicates higher loss for the first model.

## Abstract

| Quantity | Command | Writer | Input | Output |
|---|---|---|---|---|"""]
    for k,label in ABSTRACT.items():
        f,v,w,p=fields[k]
        rows.append(f"| {label} | `{k}` | `{w}` | `{p}` | `{f}` |")
    rows.append("""
## From forecasts to analysis tables

| Results and intermediate files | Driver or writer | Sources |
|---|---|---|
| folds.csv, screen.csv, manifest.csv | src/smaplocal/design.py | Measured tables and target list |
| micro/test.csv and choices per fold | src/smaplocal/study.py | Fold-specific training, validation and test masks |
| short_check/test.csv | experiments/microbiome/short_check.py | Short-library fits with extended optimiser budget |
| comparadores/results/scores.csv | experiments/microbiome/comparadores/bench.py | Shared microbial test rows, 11 benchmark forecasts |
| simulation/test.csv | experiments/simulation/simulation.py | Seeded laws G, T, S, TS and M |
| energy_v2/test.csv and monthly_1/recursive*.csv | experiments/energy/energy.py and src/smaplocal/recursive.py | Frozen daily observations, temporal splits |
| ribeiro/forecasts.csv, means.csv and reference.csv | src/smaplocal/seasonal.py | Frozen daily observations for the first two. Separate downloaded historical series for the third. |
| replica/energia/runs and contrasts.csv | experiments/energy/years.py and exports/energia/tables.py | Earlier validation windows, same test dates |
| replica/ponte/comparisons.csv | experiments/microbiome/bridge/ponte.py | Matched old and current origins, earlier limits, time and lag controls |
| replica/ponte/presence*_pred.csv | experiments/microbiome/bridge/tempo.py | One-day fits with indicators of zeros in the delays |
| replica/ponte/hidden.csv | experiments/microbiome/bridge/hidden.py | Observed days hidden at random and imputed by three rules |
| last_scores.csv | experiments/microbiome/last.py | Main microbial fits with the last observed value as imputation |
| none_scores.csv and none_choices.csv | experiments/microbiome/last.py | Main microbial fits without imputation |
| floor_scores.csv | experiments/simulation/floor.py | Laws G, T, S, TS and M with and without the lower limit of the beta likelihood |
| simulation_bounded/test.csv | experiments/simulation/simulation.py | Laws G, T, S and TS with the state bounded at logit(0.01) |
| replica/diagnosticos/limites.csv and bounded.csv | exports/limites.py | Contrasts under five representations of zeros, and the bounded laws |
| tables/series.csv, contrasts.csv, simulation.csv, energy.csv | exports/evaluate.py | Archived origin scores and selected fits |
| tables/removal.csv, unpenalised.csv, free_comparisons.csv | exports/removal.py | Choices and scores available to the selector without the optional penalty |
| tables/coverage.csv and cover_free.csv | exports/calibrate.py | Origin-level distribution parameters and observed responses |
| tables/delta.json, delta_fixed.csv, delta_local.csv | exports/delta.py | Uniform example and measured one-day ZIB forecasts with and without residuals |
| tables/crossing.csv | exports/crossing_check.py | Exact decimal quantiles under the constructed law |
| replica/diagnosticos/intervals.csv and lawS.csv | exports/diagnosticos.py | Replicate resampling and leave-one-panel diagnostics |

## Tables and generated paragraphs

| Table or passage | Writer | Inputs | Output |
|---|---|---|---|
| 1 | paper/artigo/theory.tex | Definitions of EDM and AR | Conceptual dictionary |
| 2 | paper/artigo/theory.tex | Restrictions in the likelihood | Model definitions |
""".rstrip())
    for f,(w,s) in TABLES.items():
        rows.append(f"| {LOCATIONS.get(f,'Sensitivity analysis')} | `{w}` | `{s}` | `{f}` |")
    rows.append("""
## Figures

The paper uses the classic layout. The standalone Springer sources use
`Fig1.pdf`, `Fig2.pdf` and `Fig3.pdf` for the first three rows, in order. The three earlier drawings in
`original/` are retained for regression checks against the signed-gap draft.
The alternate drawings
use `figures/figure-redesign/redesign.py`. Its inputs are produced afresh by
`figures/exportar.py`, `figures/coordinates.py` and `exports/energia/tables.py`.
The plot archive supplies regression targets only. Outputs are relative to
`paper/generated/figures/`.

| Figure | Source data | Drawing | Output |
|---|---|---|---|
| 1 | 1_serie_alvo, 1_settings, 1_biblioteca, 1_pesos_diarios_Jr, 1_cdf, 1_previsoes | figures/classic.py, neighbourhood | classic/neighbourhood.pdf |
| 2 | 2_coordenadas, law M | figures/classic.py, omitted | classic/omitted.pdf |
| 3 | 3_series, 3_contrastes, seven paired comparisons | figures/classic.py, micro_effects | classic/micro_effects.pdf |
| Original 1 | Measured SA_X_0002, folds.csv, micro/SA_X_0002_0_1_7 | figures/figures.py, example | original/neighbourhood.pdf |
| Original 2 | simulation/test.csv, law M | figures/figures.py, panels | original/omitted.pdf |
| Original 3 | tables/series.csv, series-specific comparisons | figures/figures.py, contrast | original/micro_effects.pdf |
| Redesign 1 | 0_vertices, 0_arestas | cube | redesign/models.pdf |
| Redesign 2 | 1_serie_alvo, 1_previsoes, 1_cdf, 1_pesos_diarios_Jr, 1_biblioteca, 1_settings | neighbourhood | redesign/neighbourhood.pdf |
| Redesign 3 | 2_coordenadas, 2_medias_ep | omitted | redesign/omitted.pdf |
| Redesign 4 | 3_contrastes, 3_series | micro_effects | redesign/micro_effects.pdf |
| Redesign 5 | 4_resumo, energia/contrasts | energy | redesign/energy.pdf |
| Redesign S1 | 1_m_theta_H, 4_m_theta_H | support | redesign/support.pdf |

## Exceptions and reading the field index

Tables 1 and 2 define models. Equation constants, time indices, model names,
algorithm settings, dates, bibliographic identifiers and fixed explanatory
text are inventoried in [the exceptions register](verification/exceptions.md).
They are not hand-entered substitutes for fitted table entries. Some
numerical statements in the frozen prose require the separate checks listed
there. The test for generated fields does not cover arbitrary new prose.

The index gives a row for every command and every cell containing a digit.
Coordinates count data rows and columns starting at one in the generated
fragment. For exact TeX tokens, use `replica/result-fields.csv` after level 1.
A range or a numerator and denominator can occupy one cell.

| Location | Command or cell | Writer | Inputs | Output |
|---|---|---|---|---|""")
    for f,k,v,w,p in items:
        loc="Table "+LOCATIONS[f] if f in TABLES else "Macro"
        rows.append(f"| {loc} | `{k}` | `{w}` | `{p}` | `{f}` |")
    return "\n".join(rows).replace("\\\x60","\x60")+"\n"


if __name__=="__main__":
    (ROOT/"MAP.md").write_text(render(),encoding="utf8",newline="\n")
