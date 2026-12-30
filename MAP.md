# From a reported result to the calculation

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
|---|---|---|---|---|
| Number of microbial series | `numberASV` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| State gain at one day, with a past error | `gainStateMAOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |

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
| 3 | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| 4 | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| 5 | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| 6 | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| 7 | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| 8 | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| 9 | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| 10 | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| S1 | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| S2 | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| S3 | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| S4 | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| S5 | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| S6 | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| S7 | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| S8 | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| S9 | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| S10 | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| S11 | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| S12 | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| S13 | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| S14 | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| S15 | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| S16 | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| S17 | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |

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
|---|---|---|---|---|
| Macro | `levelsA` | `exports/publish.py` | `tables/crossing.csv` | `artigo/numbers.tex` |
| Macro | `levelsB` | `exports/publish.py` | `tables/crossing.csv` | `artigo/numbers.tex` |
| Macro | `slopenominal` | `exports/publish.py` | `tables/crossing.csv` | `artigo/numbers.tex` |
| Macro | `slopeshifted` | `exports/publish.py` | `tables/crossing.csv` | `artigo/numbers.tex` |
| Macro | `slopeintegral` | `exports/publish.py` | `tables/crossing.csv` | `artigo/numbers.tex` |
| Macro | `exDay` | `exports/publish.py` | `tables/example.csv` | `artigo/numbers.tex` |
| Macro | `exE` | `exports/publish.py` | `tables/example.csv` | `artigo/numbers.tex` |
| Macro | `exTau` | `exports/publish.py` | `tables/example.csv` | `artigo/numbers.tex` |
| Macro | `exTheta` | `exports/publish.py` | `tables/example.csv` | `artigo/numbers.tex` |
| Macro | `exM` | `exports/publish.py` | `tables/example.csv` | `artigo/numbers.tex` |
| Macro | `panels` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `changeLocalAR` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `errorLocalAR` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `winsLocalAR` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `changeAgainstMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `errorAgainstMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `winsAgainstMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `changeLocalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `errorLocalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `winsLocalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `changeGlobalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `errorGlobalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `winsGlobalMA` | `exports/publish.py` | `simulation/test.csv` | `artigo/numbers.tex` |
| Macro | `distGar` | `exports/publish.py` | `tables/oracle_distance.csv` | `artigo/numbers.tex` |
| Macro | `distLar` | `exports/publish.py` | `tables/oracle_distance.csv` | `artigo/numbers.tex` |
| Macro | `distGma` | `exports/publish.py` | `tables/oracle_distance.csv` | `artigo/numbers.tex` |
| Macro | `distLma` | `exports/publish.py` | `tables/oracle_distance.csv` | `artigo/numbers.tex` |
| Macro | `diffQuad` | `exports/publish.py` | `tables/oracle_distance.csv` | `artigo/numbers.tex` |
| Macro | `StateOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `StateMAOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateMAOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateMAOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `MemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsMemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainMemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `GlobalMemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsGlobalMemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainGlobalMemOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `origOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `DMOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `StateThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `StateMAThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateMAThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateMAThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `MemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsMemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainMemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `GlobalMemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsGlobalMemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainGlobalMemThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `origThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `DMThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `StateSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `StateMASeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsStateMASeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainStateMASeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `MemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsMemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainMemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `GlobalMemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `winsGlobalMemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `gainGlobalMemSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `origSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `DMSeven` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `numberASV` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `newGroup` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `seriesRare` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `diffRare` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `pRare` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `diffFew` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `allFolds` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `eligibleFolds` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `validSeven` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `maxFeasible` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `maxShort` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `totalLarge` | `exports/publish.py` | `folds.csv` | `artigo/numbers.tex` |
| Macro | `nFlip` | `exports/publish.py` | `tables/grid_diagnosis.csv` | `artigo/numbers.tex` |
| Macro | `nTied` | `exports/publish.py` | `tables/grid_diagnosis.csv` | `artigo/numbers.tex` |
| Macro | `betterShort` | `exports/publish.py` | `tables/hypotheses.json` | `artigo/numbers.tex` |
| Macro | `coverLocalOne` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverLocalThree` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverLocalSeven` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverResidualOne` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverResidualThree` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverResidualSeven` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverFreeOne` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverFreeThree` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coverFreeSeven` | `exports/publish.py` | `tables/cover_free.csv` | `artigo/numbers.tex` |
| Macro | `coveredOne` | `exports/publish.py` | `tables/coverage.csv` | `artigo/numbers.tex` |
| Macro | `coveredThree` | `exports/publish.py` | `tables/coverage.csv` | `artigo/numbers.tex` |
| Macro | `coveredSeven` | `exports/publish.py` | `tables/coverage.csv` | `artigo/numbers.tex` |
| Macro | `anchorAllOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nAllOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorAllThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nAllThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorAllSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nAllSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorLowOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nLowOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorLowThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nLowThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorLowSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nLowSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorHighOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nHighOne` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorHighThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nHighThree` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `anchorHighSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `nHighSeven` | `exports/publish.py` | `tables/removal.csv` | `artigo/numbers.tex` |
| Macro | `shortMedian` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `shortP` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `shortFlags` | `exports/publish.py` | `micro/choices.csv` | `artigo/numbers.tex` |
| Macro | `shortAgain` | `exports/publish.py` | `tables/short_check.csv` | `artigo/numbers.tex` |
| Macro | `shortCount` | `exports/publish.py` | `tables/short_check.csv` | `artigo/numbers.tex` |
| Macro | `shortFailures` | `exports/publish.py` | `tables/short_check.csv` | `artigo/numbers.tex` |
| Macro | `nMonth` | `exports/publish.py` | `tables/energy.csv` | `artigo/numbers.tex` |
| Macro | `recChosenA` | `exports/publish.py` | `energy_v2/monthly_1/recursive.csv` | `artigo/numbers.tex` |
| Macro | `recChosenD` | `exports/publish.py` | `energy_v2/monthly_1/recursive.csv` | `artigo/numbers.tex` |
| Macro | `recChosenF` | `exports/publish.py` | `energy_v2/monthly_1/recursive.csv` | `artigo/numbers.tex` |
| Macro | `recFixedA` | `exports/publish.py` | `energy_v2/monthly_1/recursive_fixed.csv` | `artigo/numbers.tex` |
| Macro | `recFixedD` | `exports/publish.py` | `energy_v2/monthly_1/recursive_fixed.csv` | `artigo/numbers.tex` |
| Macro | `recFixedF` | `exports/publish.py` | `energy_v2/monthly_1/recursive_fixed.csv` | `artigo/numbers.tex` |
| Macro | `timeLong` | `exports/publish.py` | `tables/energy.csv` | `artigo/numbers.tex` |
| Macro | `timeLongControl` | `exports/publish.py` | `tables/energy.csv` | `artigo/numbers.tex` |
| Macro | `controlMonth` | `exports/publish.py` | `tables/energy.csv` | `artigo/numbers.tex` |
| Macro | `freeSmapOne` | `exports/publish.py` | `tables/free_comparisons.csv` | `artigo/numbers.tex` |
| Macro | `oldSmapOne` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `freeSmapThree` | `exports/publish.py` | `tables/free_comparisons.csv` | `artigo/numbers.tex` |
| Macro | `oldSmapThree` | `exports/publish.py` | `tables/contrasts.csv` | `artigo/numbers.tex` |
| Macro | `sTimeCount` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeShare` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeRisk` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeLow` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeHigh` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeDiff` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTimeRiskDiff` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointCount` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointShare` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointRisk` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointLow` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointHigh` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointDiff` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJointRiskDiff` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sPanel` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sDay` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJmean` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sLmean` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sObs` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTheta` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sThetaL` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sLval` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sJval` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTval` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sGval` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sTrue` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sMassL` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sMassJ` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `sMassTrue` | `exports/diagnosticos.py` | `simulation/S_*_7/{test.csv,choices.csv,forecast.npz}` | `artigo/numbers.tex` |
| Macro | `betaPp` | `exports/diagnosticos.py` | `energy_v2/test.csv, ribeiro/forecasts.csv` | `artigo/numbers.tex` |
| Macro | `smapPp` | `exports/diagnosticos.py` | `energy_v2/test.csv, ribeiro/forecasts.csv` | `artigo/numbers.tex` |
| Macro | `seasonDiff` | `exports/diagnosticos.py` | `energy_v2/test.csv, ribeiro/forecasts.csv` | `artigo/numbers.tex` |
| Macro | `seasonGain` | `exports/diagnosticos.py` | `energy_v2/test.csv, ribeiro/forecasts.csv` | `artigo/numbers.tex` |
| Macro | `drawsUsed` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv` | `artigo/numbers.tex` |
| Macro | `altStateGain` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJTRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJTWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJrTr` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJrTrRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroAltJrTrWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTr` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJTRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJTWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJrTr` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJrTrRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroValJrTrWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossMainJ` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossAltJ` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossIndJ` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossMainT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossAltT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroLossIndT` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `shareLow` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `shareHigh` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `shareBoundLow` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `shareBoundHigh` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `boundState` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `boundStateError` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `artigo/bound.tex` |
| Macro | `hiddenBeatMean` | `exports/limites.py` | `replica/ponte/hidden.csv` | `artigo/bound.tex` |
| Macro | `hiddenBeatLast` | `exports/limites.py` | `replica/ponte/hidden.csv` | `artigo/bound.tex` |
| Macro | `hiddenExcess` | `exports/limites.py` | `replica/ponte/hidden.csv` | `artigo/bound.tex` |
| Macro | `lastOne` | `exports/limites.py` | `last_scores.csv` | `artigo/bound.tex` |
| Macro | `lastThree` | `exports/limites.py` | `last_scores.csv` | `artigo/bound.tex` |
| Macro | `lastSeven` | `exports/limites.py` | `last_scores.csv` | `artigo/bound.tex` |
| Macro | `onesCount` | `exports/limites.py` | `inputs.zip` | `artigo/bound.tex` |
| Macro | `onesSeries` | `exports/limites.py` | `inputs.zip` | `artigo/bound.tex` |
| Macro | `observedTotal` | `exports/limites.py` | `inputs.zip` | `artigo/bound.tex` |
| Macro | `zeroIndJTThree` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTThreeRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTThreeWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrThree` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrThreeRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrThreeWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTSeven` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTSevenRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJTSevenWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrSeven` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrSevenRange` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `zeroIndJrTrSevenWins` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `artigo/bound.tex` |
| Macro | `simStateS` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simStateSError` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simStateTS` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simStateTSError` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simTimeT` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simTimeTError` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simErrorT` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `simErrorTError` | `exports/precision.py` | `simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorLow` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorHigh` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorErrorLaw` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorWithG` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorWithoutG` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorWithS` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorWithoutS` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorErrorGain` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorErrorGainError` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorStateLoss` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorStateLossError` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorTimeGain` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `floorTimeGainError` | `exports/precision.py` | `floor_scores.csv, simulation/test.csv` | `artigo/precision.tex` |
| Macro | `massFreeOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapFreeOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `massFreeThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapFreeThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `massLocalOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapLocalOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `massLocalThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapLocalThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `massResidualOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapResidualOne` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `massResidualThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `gapResidualThree` | `exports/precision.py` | `micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv` | `artigo/precision.tex` |
| Macro | `seasonRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `seasonClassic` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `seasonClassicRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `dailyStateWeekRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `dailyStateMonthRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `dailyStateTwoMonthsRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `monthStateRange` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `dailyMemoryWeek` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `dailyMemoryMonth` | `exports/precision.py` | `energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv` | `artigo/precision.tex` |
| Macro | `fixedErrors` | `exports/precision.py` | `energy_v2/monthly_1/recursive_fixed.csv` | `artigo/precision.tex` |
| Macro | `recursiveErrors` | `exports/precision.py` | `energy_v2/monthly_1/recursive_fixed.csv` | `artigo/precision.tex` |
| Macro | `measuredOriginsOne` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateOne` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateOneRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorOne` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorOneRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainOne` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainOneRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredOriginsThree` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateThree` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateThreeRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorThree` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorThreeRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainThree` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainThreeRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredOriginsSeven` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateSeven` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredStateSevenRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorSeven` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredErrorSevenRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainSeven` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `imputedGainSevenRange` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredFolds` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredMedian` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `measuredMax` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `zibCoding` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `zibCodingRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapMain` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapMainRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapAlt` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapAltRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapInd` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapIndRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapTimeInd` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `smapTimeIndRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `sameLimit` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `sameLimitRange` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossMainJ` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossAltJ` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossIndJ` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossMainT` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossAltT` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `errorLossIndT` | `exports/precision.py` | `micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv` | `artigo/precision.tex` |
| Macro | `keptPlain` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptPlainOne` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptPlainThree` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptPlainSeven` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptError` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptErrorOne` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptErrorThree` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `keptErrorSeven` | `exports/precision.py` | `tables/selection.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `exLossG` | `exports/precision.py` | `tables/example.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `exLossJ` | `exports/precision.py` | `tables/example.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `exLossJr` | `exports/precision.py` | `tables/example.csv, micro/test.csv` | `artigo/precision.tex` |
| Macro | `gapNode` | `exports/delta.py` | `tables/delta.json, constructed uniform example` | `artigo/gap_values.tex` |
| Macro | `gapRest` | `exports/delta.py` | `tables/delta.json, constructed uniform example` | `artigo/gap_values.tex` |
| Macro | `gapFirst` | `exports/delta.py` | `tables/delta.json, constructed uniform example` | `artigo/gap_values.tex` |
| Macro | `gapSecond` | `exports/delta.py` | `tables/delta.json, constructed uniform example` | `artigo/gap_values.tex` |
| Macro | `gapOrigins` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapEligible` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapSeries` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapPositive` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapChoice` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapSmall` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapLimited` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapNear` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapOther` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapCut` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapNearError` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapOtherError` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapFlipA` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapFlipB` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapClearA` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapClearB` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapFlatA` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapFlatB` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapOpposite` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Macro | `gapTies` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gap_values.tex` |
| Table 3 | `r1c2` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c3` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c4` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c5` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c6` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c7` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c8` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c9` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r1c10` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c2` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c3` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c4` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c5` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c6` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c7` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c8` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c9` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r2c10` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c2` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c3` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c4` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c5` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c6` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c7` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c8` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c9` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r3c10` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c2` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c3` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c4` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c5` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c6` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c7` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c8` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c9` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r4c10` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c2` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c3` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c4` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c5` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c6` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c7` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c8` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c9` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 3 | `r5c10` | `exports/publish.py` | `tables/simulation.csv` | `artigo/laws.tex` |
| Table 4 | `r1c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r1c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r2c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r3c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r4c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r5c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c2` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c3` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c4` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c5` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c6` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c7` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c8` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 4 | `r6c9` | `exports/publish.py` | `tables/selection.csv` | `artigo/chosen.tex` |
| Table 5 | `r1c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r1c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r2c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r3c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r4c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r5c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r6c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r7c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r8c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 5 | `r9c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/contrasts.csv` | `artigo/micro_contrasts.tex` |
| Table 6 | `r1c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r1c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r2c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r3c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r4c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r5c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r6c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r7c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r8c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r9c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r10c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c2` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c3` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c4` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c5` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c6` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c7` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c8` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c9` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 6 | `r11c10` | `exports/diagnosticos.py` | `micro/test.csv, tables/unpenalised.csv, comparadores/results/scores.csv, tables/free_comparisons.csv` | `artigo/benchmarks.tex` |
| Table 7 | `r1c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r1c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r1c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r1c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r1c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r2c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r2c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r2c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r2c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r2c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r3c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r3c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r3c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 7 | `r3c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `artigo/gaps.tex` |
| Table 8 | `r1c2` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c3` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c4` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c5` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c6` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c7` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c8` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c9` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c10` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r1c11` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c1` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c2` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c3` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c4` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c5` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c6` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c7` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c8` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c9` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c10` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r2c11` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c1` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c2` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c3` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c4` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c5` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c6` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c7` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c8` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c9` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c10` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r3c11` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c1` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c2` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c3` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c4` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c5` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c6` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c7` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c8` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c9` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c10` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 8 | `r4c11` | `exports/publish.py` | `tables/energy.csv` | `artigo/energy_scores.tex` |
| Table 9 | `r1c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r1c10` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r2c10` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r3c10` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r4c10` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 9 | `r5c10` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `artigo/years.tex` |
| Table 10 | `r1c2` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r1c3` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r1c4` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r1c5` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r2c2` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r2c3` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r2c4` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r2c5` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r3c2` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r3c3` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r3c4` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table 10 | `r3c5` | `exports/precision.py` | `ribeiro/{ar,monthly}.csv` | `artigo/seasonal.tex` |
| Table S1 | `r1c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r1c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r1c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r2c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r2c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r2c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r3c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r3c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r3c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r4c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r4c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r4c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r5c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r5c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r5c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r6c2` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r6c3` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S1 | `r6c4` | `exports/precision.py` | `series_info.csv` | `suplemento/series.tex` |
| Table S2 | `r1c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r1c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r2c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r3c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r4c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r5c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c2` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c3` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c4` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c5` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c6` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c7` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S2 | `r6c8` | `exports/publish.py` | `tables/selection.csv` | `suplemento/support.tex` |
| Table S3 | `r1c2` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S3 | `r1c3` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S3 | `r2c2` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S3 | `r2c3` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S3 | `r3c2` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S3 | `r3c3` | `exports/limites.py` | `replica/ponte/hidden.csv` | `suplemento/hidden.tex` |
| Table S4 | `r1c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r1c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r1c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r1c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r1c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r1c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r2c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r3c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r4c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r5c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r6c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r7c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r8c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r9c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c3` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c4` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c5` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c6` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c7` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S4 | `r10c8` | `exports/precision.py` | `none_scores.csv, none_choices.csv, micro/test.csv` | `suplemento/measured.tex` |
| Table S5 | `r1c2` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c3` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c4` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c5` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c6` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c7` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r1c8` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c2` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c3` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c4` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c5` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c6` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c7` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r2c8` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c2` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c3` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c4` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c5` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c6` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c7` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r3c8` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c2` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c3` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c4` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c5` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c6` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c7` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r4c8` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c2` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c3` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c4` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c5` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c6` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c7` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S5 | `r5c8` | `exports/publish.py` | `tables/simulation.csv` | `suplemento/laws_control.tex` |
| Table S6 | `r1c2` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c3` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c4` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c5` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c6` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c7` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c8` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c9` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c10` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r1c11` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c2` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c3` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c4` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c5` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c6` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c7` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c8` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c9` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c10` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r2c11` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c2` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c3` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c4` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c5` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c6` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c7` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c8` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c9` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c10` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r3c11` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c2` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c3` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c4` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c5` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c6` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c7` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c8` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c9` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c10` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S6 | `r4c11` | `exports/limites.py` | `simulation/test.csv, simulation_bounded/test.csv, simulation.py` | `suplemento/bounded.tex` |
| Table S7 | `r1c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r1c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r1c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r1c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r1c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r1c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r2c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r3c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r4c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r5c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r6c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r7c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r8c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c2` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c3` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c4` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c5` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c6` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S7 | `r9c7` | `exports/precision.py` | `simulation/test.csv, simulation_bounded/test.csv` | `suplemento/laws_pairs.tex` |
| Table S8 | `r1c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r1c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r1c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r1c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r1c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r1c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r2c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r3c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r4c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r5c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r6c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r7c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r8c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r9c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r10c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c2` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c3` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c4` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c5` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c6` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S8 | `r11c7` | `exports/publish.py` | `tables/contrasts.csv` | `suplemento/benchmark_h.tex` |
| Table S9 | `r1c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r1c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r1c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r1c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r1c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r1c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r2c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r3c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r4c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r5c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r6c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r7c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r8c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r9c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r10c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r11c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c2` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c3` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c4` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c5` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c6` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S9 | `r12c7` | `exports/publish.py` | `tables/removal.csv` | `suplemento/anchor.tex` |
| Table S10 | `r1c1` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r1c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r1c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r1c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r1c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r1c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c1` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r2c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c1` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r3c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r4c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r4c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r4c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r4c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r4c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r5c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r5c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r5c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r5c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r5c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r6c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r6c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r6c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r6c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r6c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r7c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r7c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r7c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r7c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r7c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r8c2` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r8c3` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r8c4` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r8c5` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S10 | `r8c6` | `exports/ponte/escrever.py` | `replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, replica/ponte/retry_choices.csv, micro/test.csv` | `suplemento/bridge.tex` |
| Table S11 | `r1c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r1c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r1c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r1c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r1c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c1` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r2c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r3c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r3c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r3c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r3c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r3c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c1` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r4c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r5c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r5c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r5c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r5c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r5c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r6c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r6c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r6c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r6c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r6c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c1` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r7c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r8c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r8c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r8c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r8c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r8c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c1` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r9c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r10c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r10c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r10c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r10c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S11 | `r10c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence.tex` |
| Table S12 | `r1c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r1c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r1c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r1c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r1c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r1c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r2c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r3c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r4c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c2` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r5c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c3` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c4` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c5` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c6` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c7` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S12 | `r6c8` | `exports/limites.py` | `micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv` | `suplemento/presence_h.tex` |
| Table S13 | `r1c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r1c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r1c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r1c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r1c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r2c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r2c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r2c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r2c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r2c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r3c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c6` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r4c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c6` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r5c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c6` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r6c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c6` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r7c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c1` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c3` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c4` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c5` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c6` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c7` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S13 | `r8c8` | `exports/publish.py` | `energy_v2/choices.csv, energy_v2/*/screen.csv` | `suplemento/energy_settings.tex` |
| Table S14 | `r1c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r1c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c3` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r2c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c3` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r3c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c3` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r4c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r5c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r6c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c2` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c3` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c4` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c5` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c6` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c7` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c8` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S14 | `r7c9` | `exports/precision.py` | `energy_v2/*/test.csv` | `suplemento/energy_ranges.tex` |
| Table S15 | `r1c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r1c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r2c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r3c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r4c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r5c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r6c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r7c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r8c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r9c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r10c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r11c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r12c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c1` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r13c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r14c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c2` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c3` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c4` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c5` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c6` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c7` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c8` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S15 | `r15c9` | `exports/energia/tables.py` | `replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv` | `suplemento/years_full.tex` |
| Table S16 | `r1c2` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S16 | `r1c3` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S16 | `r2c2` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S16 | `r2c3` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S16 | `r3c2` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S16 | `r3c3` | `exports/publish.py` | `ribeiro/reference.csv` | `suplemento/ribeiro.tex` |
| Table S17 | `r1c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r1c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r1c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r1c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r1c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r1c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r2c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r3c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r3c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r3c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r3c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r3c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r4c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c2` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r5c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r6c1` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r6c3` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r6c4` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r6c5` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
| Table S17 | `r6c6` | `exports/delta.py` | `tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}` | `suplemento/gap_steps.tex` |
