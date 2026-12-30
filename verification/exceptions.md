# Which numbers come from code?

The original manuscript has 169 distinct result commands in
`numbers.tex`. The supplement uses the same definitions. One additional
command, `altStateGain`, comes from `artigo/bound.tex`. The revised paper adds 24
commands shared by both copies of `gap_values.tex`. The abstract contains
no literal numerical estimates. The common definitions include some auxiliary
results that are retained for continuity even when the prose does not use
them.

After level 1, open `replica/result-fields.csv` in the run directory identified
by `.runs/latest-1.json`. It lists each unique command once and indexes
the data rows and columns of all 16 empirical tables, starting at one.
The 809 cells containing digits include row keys such as a year, a horizon
or the name of the 39-level score. A cell containing a range, a pair of
coordinates, or a count with its denominator is one field. The audit also
compares every nonnumeric label and every sign in the generated fragments.
It normalises only line endings. A second decimal place is never reconstructed
by dividing already rounded numbers.

## Formatting and units

| Location | Fields supplied by scripts | Display rule |
|---|---|---|
| Article, Table 3 | Law means and excess over the oracle | Oracle in proportions, five decimals. The other columns use the ratio of procedure and oracle means, in percent to two decimals. |
| Article, Table 4 | Fold counts, dimensions and support | Integer counts and displayed median dimension. Median of within-fold median Kish sizes to one decimal. |
| Article, Tables 5 and 6 | Median paired percent change, conditional resampling range and wins | Changes to two decimals and the 2.5th and 97.5th percentiles to one. Denominators are the series-specific comparator means. The family search is FREE, distinct from fixed ZIB and the supplementary SELECT. |
| Article, Table 7 | Local signed-gap checks | Absolute slope error to six decimals. Counts refer to individual forecasts. |
| Article, Table 8 | Number of chronological test origins and mean scores | Multiply a score in proportions by 100 for percentage points, then display three decimals. |
| Article, Table 9 | Test contrasts by validation period | Subset of Table S15, models without past errors, to two decimals. |
| Article, Table 10 | Seasonal mean CRPS and relative change | Score in proportions to six decimals. Change relative to the matching AR model to two decimals. |
| Supplement, Tables S2 and S5 | Support counts and simulation controls | Integer counts and percentage excess relative to the oracle to two decimals. |
| Supplement, Table S3 | Imputation of hidden days | Mean absolute error to four decimals and agreement on zeros to three, over the 45 series. |
| Supplement, Table S6 | Laws with a bounded state | Percentage of zeros over all generated days as an integer, oracle to five decimals, excess to two. |
| Supplement, Table S8 | Original SELECT comparisons | Changes to two decimals. Nominal signed-rank probabilities to three or a strict less-than label below 0.001. |
| Supplement, Table S9 | Positive-penalty choices, median, pooled and tail changes, win/tie/loss counts | Integer numerators and denominators. Relative changes to two decimals. |
| Supplement, Table S10 | Matched and full transfer contrasts | Origin counts, defined ratios and wins as integers. Means to five decimals and median changes to two. The matched and full samples differ. |
| Supplement, Table S11 | State weights under five representations of zeros | Means to five decimals, median changes to two and resampling limits to one, or two when one would hide the sign. |
| Supplement, Table S12 | State weights at three and seven days | Same units as Table S11, three representations of zeros. |
| Supplement, Table S13 | Joint choices and simplex lag pairs | E, lag, horizon and finite half-life as integers. A zero half-life code means infinity. Locality to three decimals and median support to one. |
| Supplement, Table S15 | Validation counts and test contrasts across windows | Counts are integers. Changes use the global model in that window and residual family, to two decimals. |
| Supplement, Table S16 | Ribeiro reconstruction | Final cumulative mean squared error to six decimals and mean absolute percentage error to two. This is a point forecast from a single origin. |
| Supplement, Table S17 | Two alternative step caps | Same error units and counts as Table 7. |

The bridge and annual-window sections include computed prose and are generated
in full, including surrounding text. Section 7.5 of the article and the related
sections of the supplement take their values from `bound.tex`.
The plots have their own numerical inputs and checks. Figure 3 shows
interquartile ranges across series, whereas Tables 5 and 6 show conditional
resampling ranges for the medians.

## Fixed text and exceptions

The following quantities are retained in the LaTeX text because they specify
a procedure, define notation or identify its source. They are not estimates
obtained by fitting the models. The analytical assertions, typography and
bibliographic metadata stay under author review.

| Location under paper/ | Fixed items and reason | Where to check |
|---|---|---|
| main.tex, ESM_1.tex, artigo/declarations.tex, artigo/related.tex and bibliography | Institutional identifiers, grant code, bibliographic years, source dates, DOI strings, chapter and section numbers, column widths and typographic spacing. | Author declarations and cited records. |
| artigo/theory.tex, Tables 1 and 2 | The relationship between lag spacing and AR order, model restrictions and interpretation of contrasts. Entries such as zero, one, E+1 and infinite half-life define the models. Neither table contains numerical test results. | Equations of sections 2–5. |
| artigo/theory.tex and suplemento/control.tex, proofs.tex | Algebraic constants, regularity assumptions, normalisations and illustrative examples, including the initial mass 1/√50, the positive CDF and the choice of step. The reported slopes and grid sizes are generated. | Mathematical proofs, exports/crossing_check.py and formula checks. |
| artigo/design.tex and suplemento/protocol.tex | E from 1 to 20, delay menus, 80% retention, E+4 rows, positive-block safeguard, primary 10⁻⁵ clipping, scale floor 10⁻⁴, coefficient and precision limits, Fisher updates, maximum step 1.25, grid and optimisation budgets, λ = 25. | config/*.yaml, src/smaplocal/{design,engine,study}.py. A zero time code denotes no discount. Figure 1 uses the first series and fold and the eligible issue nearest day 55. Its displayed day, lag pair, locality and effective size come from exports/extract.py. |
| artigo/simulation.tex and suplemento/protocol.tex | Five laws, eight replicates, 30 burn-in and 110 retained days, two lags, one-step targets, control coefficients, precision 60, the 0.55 MA parameter, seed and panel offsets. The law order for assigning seeds is G, T, S, TS, M regardless of process scheduling. | config/simulation.yaml and experiments/simulation/simulation.py. The simulated classical S-map control searches positive θ and compares against the separate zero setting. |
| artigo/microbiology.tex and suplemento/protocol.tex | Two inocula, three media, eight replicates, treatment labels, the original target sets, fold sizes, horizons, alternate issue days, 39-level score, interval endpoints and fixed comparator settings. | data/processed, config/microbiome.yaml, experiments/microbiome/comparadores and src/smaplocal/design.py. A measured zero is eligible. Missing data exclude the affected row. |
| suplemento/validation.tex, criteria H1–H5 and controls | Prespecified tolerances and directions, nominal test thresholds, 30% zero split, 90% nominal coverage, 85–95% acceptance range and descriptive subgroup definitions. Table headings identify fixed contrasts, lags and horizons. | protocol/, exports/evaluate.py, exports/removal.py and the generated tables/hypotheses.json in the execution workspace. |
| artigo/electricity.tex and suplemento/validation.tex | ONS series dates, Monday issues, fixed lag menus, validation and test calendars, seasonal orders, θ = 1 sensitivity, historical 222-month fitting interval and ten forecast months. | data/processed/ear.csv, config/energy.yaml, experiments/energy and src/smaplocal/{seasonal,recursive}.py. The daily data run through 12 October 2026. The monthly experiment drops the incomplete final month. |
| Generated sensitivity sections | The text templates retain the labels and definitions of the earlier bounds 10⁻³ and 10⁻⁶, the common 10⁻⁵ rule, the 39 grid levels, the extra temporal options and the year windows from 2015 to 2018. The endpoint 2019 is the fixed refit date. | exports/limites.py, exports/ponte/escrever.py and exports/energia/tables.py, together with the experiment configurations. |
| suplemento/diagnostics.tex | The 54 paired scores in each law S panel follow from the fixed lag and every-second-day issue design. Units of 10⁻⁴, quadrature orders 256 and 512, treatment count, resampling size and seed 18122027 specify the analysis. | Each simulation/S_*_7/test.csv contains 54 rows. The count is checked by exports/diagnosticos.py and verification/test_numbers.py. |
| Signed-gap diagnostic | Fixed grid sizes, step caps, decile definition and numerical thresholds describe the exploratory calculation. | protocol/DELTA-2026-12-18.md and exports/delta.py |
| Figure and table headers throughout | Labels such as AR(2), ARMA(2,1), one, three and seven days, θ = 10, 100% weight normalisation, probability levels and axis units describe the calculation. | Plotting programs, underlying CSVs and LaTeX captions. |

## Limits of the checks

The result ledger links script outputs to their input tables. The read-only
regression gate compares all 23 generated LaTeX fragments against the
published-precision references before copying any of them into the paper.
The tests also reject a deliberately altered digit in a temporary candidate.
They verify several statements phrased in words, including the absence of
ties or reversals under the 39-level check, the three zero medians for H1a,
the directions of the comparator medians and the position of the resampling
ranges relative to zero. The independent audit programs recompute the
resampling, the bridge between protocols, the monthly comparison and the
law S diagnostics. These checks do not prove every scientific interpretation
or preclude a deliberate change to both the code and the reference files.
Custom sensitivity experiments may require new labels, templates or proof
assumptions. They should never replace these fixed references.
