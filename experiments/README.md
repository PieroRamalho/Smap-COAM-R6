# Experiment drivers

Run from the repository root. Each level 2 command starts from the processed input files. It generates a fresh set of predictions before opening the corresponding reference table for comparison.

    python run_all.py --level 2 --only energy --nproc 10
    python run_all.py --level 2 --only simulation --nproc 10
    python run_all.py --level 2 --only microbiome --nproc 10

Use level 3 to execute the full designs from the downloaded sources. The level 2 cases are fixed examples. They do not replace full-sample comparisons. For background on the raw files and redistribution, see [the data guide](../data/README.md).

## Code and output locations

[drivers.py](drivers.py) reads the three YAML files, validates the search grids and copies the numerical modules into the run directory. Historical programs resolve their own paths relative to their source. The staged layout preserves those paths while keeping generated files out of the source tree. The programs use a UTF-8 subprocess, single-threaded BLAS and the requested worker limit. Some operations are serial. Source and configuration fingerprints, inputs and output hashes belong to the run manifest.

In the table, C denotes the run's `entrega/codigo` directory and R denotes its `replica` directory. Each new run uses a settings file in C. Within an interrupted fit, a completed case has an `ok` marker. Comparator folds write an atomic NPZ file with an origin signature. Keep work directories specific to their input and configuration hashes.

| Components | Source | Staged outputs |
|---|---|---|
| Measurement masks, delay screening, Gaussian and beta scores | [design.py](../src/smaplocal/design.py) | C/folds.csv, C/screen.csv, C/manifest.csv |
| Innovation filter, Fisher scoring, support fallback and Kish size | [engine.py](../src/smaplocal/engine.py) | Used within the next step |
| One-step profile, full re-evaluation, local refinement and test refit | [study.py](../src/smaplocal/study.py) | test.csv, choices.csv and per-case validation.csv and forecast.npz in each experiment directory |
| Simulations and classical S-map | [simulation.py](simulation/simulation.py) | C/simulation |
| Daily and monthly direct fits | [energy.py](energy/energy.py) | C/energy_v2 |
| Seasonal beta, Kumaraswamy, unit Burr XII and the historical benchmark | [seasonal.py](../src/smaplocal/seasonal.py) | C/ribeiro/forecasts.csv, parameters.csv, means.csv and reference.csv |
| Local MA recursion and frozen control | [recursive.py](../src/smaplocal/recursive.py) | C/energy_v2/monthly_1/recursive.csv and recursive_fixed.csv |
| Alternative daily validation years | [years.py](energy/years.py) | R/energia/calendar.csv and R/energia/runs |
| Measured replicate transfer | [study.py](../src/smaplocal/study.py) | C/micro |
| Eleven comparison procedures | [bench.py](microbiome/comparadores/bench.py) | C/comparadores/results/scores.csv and choices.csv |
| Extra optimiser budget for short libraries | [short_check.py](microbiome/short_check.py) | C/short_check |
| Earlier embedding and calendar choices, boundary conventions and grid re-scoring | [bridge](microbiome/bridge) | R/ponte/*_pred.csv, *_choices.csv, eps_grid.csv and comparisons.csv |

The original comparator engines are shipped in [comparadores/engine](microbiome/comparadores/engine). They are no longer extracted from a data ZIP. The measured abundance tables and quality flags are independently checked. The target list and all lag histories use the same folding and missingness rules as the research archive. [DATA_LICENSES.md](../DATA_LICENSES.md) describes attribution and redistribution.

## Parameters and limits

The configuration files are [simulation](../config/simulation.yaml), [microbiome](../config/microbiome.yaml) and [energy](../config/energy.yaml). Zero encodes an infinite time half-life. Theta starts at zero and is searched in increasing order. The selected profile is refined within its adjacent grid points. The optional penalty is a separate menu and is never used as the unpenalised fit. The main logit and positive-likelihood cutoffs are both 0.00001. The microbiome controls use 0.001 for the state and 0.000001 for positive inputs, with a separate common 0.001 control.

For the simulation, panel seed = base seed + 1,000 times the fixed law index + panel index. The law index follows G, T, S, TS, M irrespective of scheduling order. The synthetic trajectories have 8 replicates and 110 days. The MA-only law uses seven library replicates. Its generator is unchanged when varying the fitted embedding. The historical benchmark uses a separate 232-month input, one retrospective origin and cumulative point errors. The harmonised seasonal fits use complete months from the daily ONS snapshot and evaluate the same 93 monthly targets as the direct fits.

Changing a YAML produces a different experiment. The registered-origin assertions, complete panel requirements and publication regression checks continue to use the manuscript's design. A changed search can therefore fail a reference comparison after writing its new outputs. Keep the reference files fixed. Record discrepancies in KNOWN_DIFFERENCES.md.

## Historical comparison

[history.zip](microbiome/bridge/history.zip) contains only earlier derived results needed for the paired history comparison. It preserves 45 series-level forecast score tables from `frentes/bibliografia/reajuste-v1` and two files from `frentes/bibliografia/e-por-dobra-v1` in the authors' historical archive. These record 11,513 previously measured origins, 11,422 common historical origins and 360 earlier delay decisions. The current method never uses these results to select its own forecasts. They enter the historical diagnostic and a separate fit deliberately using the earlier embeddings. The comparison reconstructs the reported contrasts against this frozen historical baseline. It does not re-fit the superseded article.

The parent archive `repro-historica.zip` had SHA-256 `92b4fed3e17544282d83450e098f3524ffd34cf65ade5316d123d7192c75ac29`. The 47-member subset has SHA-256 `5156a20d6bd43e946a3c186214d3940838c63b2d0482d1d0beac7dfac9491985`. The CSV bytes and their internal paths are preserved.

## Origin-level regression checks

[Equivalence tests](../verification/test_equivalence.py) pair rows by origin and model. They require identical targets, no duplicate origin keys, matching structural omissions and relative error at most 1e-10 for each CRPS with absolute tolerance zero. Test reports in C are named `verification-energy.json`, `verification-simulation.json` and `verification-microbiome.json`. An error in a zero reference value is a failure. The reports give counts, maximum errors and a worst offending key. Individual model scores on the same origin share a target.

| Level 2 example | Unique target origins | CRPS entries checked |
|---|---:|---:|
| Monthly energy, 13 direct scores plus two recursive comparisons and six seasonal fits | 93 | 2,325 |
| Constant ARMA law M, panel 0, seven library replicates | 54 | 702 |
| SA_X_0002, held-out fold 0, one day, seven library replicates, 16 proposed procedures and 11 comparators | 36 | 972 |

Level 3 also checks the alternative daily windows, short-library fits, common versus distinct clipping thresholds, extra temporal options, earlier embeddings, expanded optimiser budget and finite-grid losses. A changed operating system or numerical library can alter optimiser termination near ties. Preserve that evidence and the run manifest for review.

## Driver checks on 18 December 2026

These measurements cover the fitting subprocesses in separate scratch directories on the authors' Windows machine with an i5-12400F, Python 3.14.2, single-threaded BLAS and locally available inputs. They exclude download, package installation, document production and reference extraction. They are separate from the clean-clone checks in [VERIFICATION.md](../VERIFICATION.md).

| Check | Worker limit | Wall seconds | Result |
|---|---:|---:|---|
| Level 2 monthly fits | 10 | 17.94 | 2,325 CRPS values matched exactly |
| Level 2 simulation | 10 | 5.94 | 702 matched exactly |
| Level 2 microbiome including comparators | 10 | 24.34 | 972 matched exactly |
| Full simulation driver | 5 | 141.87 | 288 panel and library combinations, 15,552 origins, 250,560 scores matched exactly |
| Full energy driver | 5 | 115.16 | 19 tables including 15 validation-window cases, 78,114 scores matched exactly |
| Full microbial delay screening | 2 | 15.1 | 1,800 folds, 13,156 candidate rows and 1,122,442 partition rows matched exactly |

In the historical monthly check, `reference_parameters.csv` matched byte for byte. The archived `reference.csv` omits the response column for redistribution. All six retained fields agreed exactly on all 30 rows. The [full-run audit](../verification/check_level3.py) checks the extra response column against the independently downloaded monthly source.

The preliminary microbial check used WC_X_0063, fold 3, horizon 1 under both library sizes, the larger optimiser budget, earlier delay and clipping choices, calendar options, grid re-scoring and the validation retry. See the [verification record](../VERIFICATION.md) for the subsequent full run.
