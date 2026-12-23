# Reproduction discrepancies

## Agreement between machines

Since 22 December 2026 the archive combines fits made on Windows and on Linux, and no single machine reproduces every score exactly. The runner reports two results. A refit is *identical* when every score satisfies the original rule, |new − reference| ≤ 10⁻¹⁰ |reference|. It *agrees* when at most 0.2% of the scores move by more than 2 × 10⁻⁵, no model mean moves by more than 5 × 10⁻⁶ and the targets coincide to 10⁻¹². Only agreement is required to continue. The tables print mean CRPS to five decimals, and 5 × 10⁻⁶ is half of the last digit. The thresholds were set after the comparisons below. A test checks that a displacement of 4 × 10⁻⁵ in one model is rejected.

On 23 December the main ZIB fits, with 1,080 folds and 42,124 origins, were repeated with CPython 3.13 and the pinned packages. In 7 folds some score moved by more than 2 × 10⁻⁵, by 0.011 at most. They have long delay vectors or few positive responses, and their likelihood is nearly flat. No median, win count or comparison printed in the article changed ([record](verification/evidence/second-platform-micro.json)).

A level 2 run on Debian Linux with CPython 3.13 and the pinned packages gave the differences below.

| Source | Scores | Largest change in a score | Outside 10⁻¹⁰ relative |
|---|---:|---:|---:|
| Monthly direct | 1,209 | 1.8e-8 | 742 |
| Selected monthly recursion check | 279 | 2.9e-6 | 279 |
| Fixed-locality recursion check | 279 | 4.4e-6 | 279 |
| Monthly seasonal fits | 558 | 5.7e-9 | 367 |
| Law M | 702 | 6.6e-11 | 48 |
| Microbial procedures | 720 | 1.6e-11 | 98 |
| Eleven microbial comparators | 495 | 1.0e-7 | 310 |

The complete simulation was also run again on a third environment, Linux with SciPy 1.15.3. Its 15,552 rows matched the archive, with a largest difference of 3.3 × 10⁻⁸ in the probability integral transform.

The next section records the first comparison, made under the strict rule.

These observations were recorded on 18 December 2026. They leave the fitted archive, manuscript, criteria and numerical tolerances unchanged. A failed refit is a failed check even when summary statistics round to the published values.

## Linux refits exceed the origin-level tolerance

A clean Debian Linux container with CPython 3.14.2 and the same Python dependency pins reproduced the 19 LaTeX fragments from the saved scores. Native refitting gave the differences below. The comparator is the recorded Windows run. The strict rule is |new − reference| ≤ 10⁻¹⁰ |reference| with no absolute allowance. The counts are **score entries**, not distinct origins, and include the three paths through the recursion checks. Full diagnostics, worst models and keys are in [linux-level2.json](verification/evidence/linux-level2.json).

| Source | Scores | Outside tolerance | Largest absolute difference | Largest relative difference |
|---|---:|---:|---:|---:|
| Monthly direct | 1,209 | 747 | 8.28e-9 | 4.56e-7 |
| Selected monthly recursion check | 279 | 279 | 1.27e-6 | 9.70e-5 |
| Fixed-locality recursion check | 279 | 276 | 1.09e-5 | 7.11e-4 |
| Monthly seasonal fits | 558 | 369 | 9.43e-9 | 6.22e-7 |
| Microbial procedures | 576 | 2 | 3.68e-14 | 1.34e-10 |
| Eleven microbial comparators | 396 | 95 | 9.95e-10 | 3.26e-8 |
| Law M | 702 | 48 | 6.55e-11 | 2.82e-9 |
| **Total** | **3,999** | **1,816** | **1.09e-5** | **7.11e-4** |

The empirical observations matched exactly. In the simulation, 19 of 54 generated targets differed by at most 1.67e-16. All paired origin keys matched. Two monthly localisation estimates differed by more than 1e-10 in an additional comparison of the choices. The monthly lag dimensions, lag spacings, half-lives and penalty choices matched. Native mathematical libraries, numeric kernels and convergence paths are plausible contributors. We have not isolated the cause.

The largest relative discrepancy occurred in the frozen path at fixed locality in June 2022. The average frozen score on this path was 0.01486319217 on Linux and 0.014863147114 in the archive. The full recursion gave 0.01482115678 and 0.01482111679. Both pairs agree at the six decimals reported. The mean state-only score for the selected monthly S-map remained 1.560 percentage points after rounding. These examples do not certify the full Linux refit.

The runner records the differences for every requested experiment, exits unsuccessfully and blocks publication from failed fits. Reproduce with `python run_all.py --level 2 --nproc 10`. The same discrepancy counts were observed in two independent Linux workspaces. Keep this issue open for the authors. Do not silently switch to an absolute tolerance or replace Linux forecasts with archived values.

## ONS data revisions

The [18 December download](data/ons-summary-2026-12-18.csv) and the study's 12 October vintage cover 9,782 common dates. Of the 9,150 nonzero differences in percentage points, 8,865 were small differences before 2025, consistent with changes in output precision. The 2025 values agreed. All 285 dates in 2026 through 12 October differed by more than 0.00001 percentage point. The largest absolute revision was 0.1552 percentage point on 12 February 2026. Its cause has not been established. Downloaded values and differences have separate filenames. The dated [study series](data/processed/ear.csv) is unchanged.

## Files, graphics and diagnostic runs

- The new measured input ZIP excludes software and legacy arrays. Its container hash necessarily changed. The four processed-file pins, individual members, missingness and observation digests are checked independently. See [data provenance](data/README.md).
- Windows PDF creation dates and file identifiers vary. Original figure streams matched after normalising the creation time and the corresponding offset. The two compiled documents matched the saved PDFs in text, geometry and pixels at 144 dpi on Windows. Linux rendered different PDF streams. Ten of sixteen plot-input files agreed byte for byte after line-ending normalisation. All sixteen passed the coordinate comparison. Six contain small numerical differences. The Linux check does not assert binary or pixel identity.
- An earlier integration test initially passed the microbial YAML to the energy plot exporter. It stopped on a missing validation-window key. Each export now uses its own configuration. This changed orchestration only.
- The historical optimiser warning, alternative bounds and one influential simulated panel were already recorded in the paper. See [protocol history](protocol/HISTORY.md) and the [diagnostic audit](verification/reports/VERIFICACAO_DIAGNOSTICOS.md). No values were substituted during packaging.

## Windows level 3 file comparison

The measured run on fa7a59f reproduced every checked score exactly. Four result files require field comparisons. The two timing tables and the comparator choices retain their own elapsed times. The historical monthly CSV contains an additional response column during local execution, omitted from redistribution. Its responses were checked directly against the source and the remaining fields matched. See the [audit evidence](verification/evidence/windows-level3.json). These expected file differences do not change the Linux finding.
