# Study history and decision record

This is a retrospective history prepared on 18 December 2026. The dated source documents in this directory are local records. There was no public registration or independent timestamp. Earlier results were known before the ARMA–EDM round. These records distinguish the original expectations, amendments made before particular analyses and later exploratory comparisons.

## Earlier manuscripts

- **Anchored likelihood.** The 48-page manuscript studied shrinkage towards a global unit-interval model and proposed the original simulation expectations. Its microbial analysis could interpolate gaps of up to three days, sometimes using information from the target, and could use held-out replicates to select the delay dimension. Those results are historical. The source PDF used to check page 20 had SHA-256 `d784d8447574f8d53ea15316dbcbe667df5da34ee775fea535b9b231c13dbb5e`.
- **Quantile grids.** The shorter papers studied a moving mass at zero and the effect of discrete quadrature on paired rankings. R5 was consolidated on 14 December. R6 and [R7](https://github.com/PieroRamalho/Smap-COAM-R6/tree/b8835a71b1c8c8bcd3790b6eee534225ce09d954) preceded the current comparison. A measured-data reanalysis covered part of the earlier design. The current manuscript uses the integral score for model selection and assessment. The theorem and constructed example make no claim that a ranking actually reversed in the current microbial test.
- **ARMA–EDM, 18 December.** The [first version](https://github.com/PieroRamalho/Smap-COAM-R6/tree/fd76b007fa1e5a65d3ec6b47fb477484858367d9) refit all 11 comparators, included a constant-coefficient MA process and distinguished calendar, state and residual information. The [later version](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d) added comparisons on matched origins, annual validation windows, resampling ranges and influence diagnostics. This repository uses that version as the publication reference. The separate redesign branch supplies an alternate figure set only.

## Original expectations and subsequent decisions

[The hypothesis register](HYPOTHESES.md) identifies E1–E7, the additional MA prediction and H1a–H5. The [initial protocol](protocolo-v1.md) is unchanged. Its SHA-256 is `0b3dbfe765a99dc89406af0de3c991981262215efc64a84e985e791097d49f58`. The [expanded index](PRE_REGISTRO.md) links amendments and numerical checks. Some of the original filenames inside those historical records refer to the former research layout.

| Timing and record | Decision and scope |
|---|---|
| 18 Dec, [before fitting](protocolo-v1.md) | Retain the retrospective list of 45 targets. Use presence and finiteness filters, preserve measured zeros, require all lags and targets, select delays in each validation fold. No interpolation. The replica transfer task can use the calendar of other complete replicates. |
| 18 Dec, same protocol | Use a finite logit representation and protect the beta likelihood from endpoints with a common bound of 10⁻⁵. The earlier state and positive-response bounds were 10⁻³ and 10⁻⁶, respectively. A common bound was recorded before refitting. No contemporaneous evidence establishes that this particular numerical value is optimal. Test targets and zero indicators were kept intact. |
| 18 Dec, [priority](prioridade.md), [budget](ajustes-v1.md) and [diagnostic plan](diagnosticos-v1.md) | Retain the pre-existing comparisons and limit the fitting budget with two-stage screening. The full local residual recursion is an exploratory check. |
| 18 Dec, [monthly comparison](ribeiro/protocolo.md) | Separate the rolling evaluation on ONS data from a one-origin reconstruction on the authors' monthly series. |
| 18 Dec, [removal analysis](remocao-ancora.md) | Focus the main paper on the unpenalised search. Preserve the optional penalty and its mathematics in the supplement. Keep SELECT for the original hypotheses. |
| 18 Dec, [energy rerun](energia-v2.md) and [short-library checks](curtas-sensibilidade.md) | Increase optimisation budgets in response to convergence warnings. Retain the prior diagnostics. The direct energy reference comes from energy_v2. |
| 18 Dec, [coverage audit](../verification/reports/verificacao_cobertura.md) | An interior beta quantile could round to one. The earlier correction affected 61 of 160,192 coverage indicators. It preceded this packaging and left selection and CRPS unchanged. |
| 18 Dec, after the review | [Resampling, law S and monthly comparison](PROTOCOLO.md), [boundary and lag checks](ponte/protocolo.md), [older-bound correction](ponte/protocolo-eps.md), [MA control](ponte/protocolo-ma.md), [time sensitivity](ponte/protocolo-tempo.md), [grid check](ponte/protocolo-reescore.md), [validation windows](energia/protocolo.md) and [optimisation retry](energia/protocolo_aviso_ma.md) are exploratory. |
| Reproduction branch | Split code from the measured input archive, expose settings in YAML, add traceability, preserve the frozen manuscript and retain numerical failures. See [known differences](../KNOWN_DIFFERENCES.md). |

The current reproduction effort does not assign a release number, change an experimental decision or approve submission.

## 18 December 2026 · Signed distance to a quantile level

The manuscript now states the joint expansion in Theorem 4 and the grid condition in Corollary 1. The supplement restores the matched-mass extension and the threshold at a = 2. The [new protocol](DELTA-2026-12-18.md) separates a paired re-scoring from a local mass perturbation after selection. The 19 pre-existing result fragments, the experiments, seeds, model rankings and source forecasts are retained.

## 30 December 2026 · Review of the complete text

Two internal readings of the manuscript led to the changes listed in [REVIEW-2026-12-30.md](REVIEW-2026-12-30.md). No earlier estimate changed. The additions are standard errors, resampling intervals for the energy comparisons, the repetition without imputation and the list of the 45 series with the rule that selected them.

The same day, two sections on the theory of the optional global penalty (S5 and S6) left the supplement, because the article sets the penalty to zero and no result depends on them. They are kept in [archive/penalty](../archive/penalty/properties.tex). The definition of the penalty and all its empirical results, including the unfavourable ones, stay in the supplement.

A panel of six automated readings of the same version was then checked claim by claim. The monthly comparator is now named as L and J, because 1.560 is the lowest test mean and not a validation choice, and the contrast with the classical S-map was added. The coverage is compared with the probability that each interval contains. A [control](../experiments/simulation/floor.py) repeats the simulation without the lower limit of the beta likelihood. It was specified after the main results were known. The dependence of the stopping rule on the batch of queries was tested on the 360 one-day folds of J_r and T_r and changed no score by more than 2e-6.
