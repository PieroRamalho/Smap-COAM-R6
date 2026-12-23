# Imputation of missing delay coordinates, 22 December 2026

Written before any forecast score was computed with completed data. The scores
of the complete-case design were known. Models, representation of zeros, grids,
selection rules, folds and comparators are those of the article. One thing
changes: how a missing delay coordinate is treated.

## Rule

- About 9% of the microbial days are missing, mostly isolated ones. The
  complete-case design dropped a delay vector when any coordinate was missing,
  which limited E to 5 although the search was declared up to 20.
- Missing days are now filled with a zero-inflated beta ARMA(2,1), the global
  model of the article with two delays and one past error. The order matches the
  median dimension of the complete-case study and the monthly energy model.
- The model is estimated on complete pairs of the library only. During selection
  the library excludes the validation replicate. Before testing it is estimated
  again on the reference replicates. The test replicate never enters.
- The filled value is the median of the one-step predictive distribution, given
  observed and previously filled values of the same replicate. It is zero when
  the predicted probability of zero is at least one half. It uses the past only,
  so it is known at every later origin. The median is kept because it is
  unchanged by the logit link.
- A filled day is a delay coordinate only. It is never an outcome, never an
  origin and never scored, and the past error is zero after it. A day missing
  before the first observation of a replicate stays missing.
- The energy series has no missing day and the simulated panels have none, so
  those experiments do not change.

## Check of the filled values

Observed days are hidden at random, one tenth of each series, and filled by the
same rule. The error is compared with carrying the last value forward and with
the predictive mean. This check describes the imputation and does not choose it.

## Outputs

All microbial experiments are run again: screening, selection, three horizons,
eleven comparators, the short-library check and the sensitivity controls. Every
result replaces its complete-case counterpart, whatever its sign.

## Addition before the forecast scores

On hidden days the median of the beta ARMA had an absolute error 5.6% larger
than the last observed value (median over series, lower in 14 of 45) and 8.0%
smaller than the predictive mean (lower in 43 of 45). The rule stays as fixed
above. The main experiment is repeated with the last observed value
(`imputation: last`) as a sensitivity check.

## Optimisation budget

With delay vectors up to E = 20, 2 to 4% of the first global fits stopped at
the limit of 130 iterations. The microbial fits were repeated with the budget
already used for the energy study, 3,000 iterations with 50 corrections. This
was decided from the convergence flags. The first scores had been seen, and
both sets are kept.
