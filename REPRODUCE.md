# Reproduce the manuscript and Online Resource 1

The reference is [bd7a991](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d). Use level 1 to regenerate the published-precision values. Use levels 2 and 3 to test estimation. The current Linux refit does **not** pass the 10⁻¹⁰ relative tolerance. The Windows test does. See [verification](VERIFICATION.md) and [differences](KNOWN_DIFFERENCES.md).

## Setup

Clone the branch while it is under review. Access to this private project is required until the authors release it.

```console
git clone --branch delta-smap https://github.com/PieroRamalho/Smap-COAM-R6.git
cd Smap-COAM-R6
```

Use 64-bit CPython 3.14.2. Create an isolated environment in PowerShell on Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r environment/requirements.txt
python -m pip check
```

If activation is unavailable, replace `python` in subsequent commands with `.\.venv\Scripts\python.exe`. On Linux use the following commands.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r environment/requirements.txt
python -m pip check
```

The pins cover the study, drawing and test dependencies from the working environment. Every run captures its own freeze. The [Linux container recipe](environment/Dockerfile) includes XeLaTeX. It can also be built with `docker build -t smap-coam-reproduction:local environment`. The runner uses Python and relative paths. It requires no make, R, CUDA or GPU.

Install [Tectonic](https://tectonic-typesetting.github.io/) or a TeX Live installation with XeLaTeX, Latin Modern, the recommended fonts and latex-extra. The first Tectonic run may download TeX resources. A prefilled Tectonic cache supports `SMAP_TECTONIC_CACHED=1`. Set `SMAP_TEX=xelatex` to choose XeLaTeX explicitly when both are available. Poppler's pdfinfo is optional. Use a short checkout path on Windows. Allow several GB for Python, TeX, the download cache and separate runs.

## Commands and expected outputs

Run each line from the repository root. Levels 1 and 2 are independent and use only checked-in data once the dependencies and TeX resources are installed.

| Command | Expected outcome |
|---|---|
| `python run_all.py --level 1` | Regenerate and compare 23 LaTeX fragments, including the four new signed-gap files. Recompute plot inputs. Render the three current figures, their three earlier versions and six alternatives. Compile `paper/main.pdf` and `paper/ESM_1.pdf`. |
| `python run_all.py --level 1 --only tables` | Regenerate numeric fields and run the paired audits. Stop before drawing. |
| `python run_all.py --level 1 --only figures` | Run through the drawing stage, including its table dependencies. |
| `python run_all.py --level 1 --only paper` | Run all dependencies and typeset both documents. Completed steps with valid hashes are reused. |
| `python run_all.py --level 2 --nproc 10` | Fit the three slices and check 3,999 scores. See the platform limits above. |
| `python data/download.py --strict-ons` | Optional independent retrieval and validation of 35 source files. Checks the current ONS files against the recorded download vintage. |
| `python run_all.py --level 3 --nproc 10` | Retrieve or verify sources, rebuild inputs, run the experiments, compare with the reference, then regenerate the paper if all gates pass. |
| `python -m pytest -q verification` | Test formulae, inputs, regression, provenance, rendering and per-origin equivalence. With no prior run, tests may start the required stages. |

For a single experiment append `--only energy`, `--only simulation` or `--only microbiome` to level 2 or 3. Level 3 with a single target stops after the fit checks. The isolated simulation needs no download. The empirical levels use the [processed snapshots](data/README.md). A current download cannot reconstruct the exact October ONS values. Full reproduction deliberately retains this series and the earlier result subset used as a historical control. Level 3 requires the research repository as well as the public sources. It does not attempt to refit superseded manuscripts.

## Signed-gap diagnostics and Overleaf sources

Level 1 now computes the post-selection analysis from the measured one-day forecasts. The [protocol](protocol/DELTA-2026-12-18.md) distinguishes the planned checks from numerical follow-up. In the run directory see `entrega/codigo/tables/delta.json`, `delta_local.csv` and `delta_fixed.csv`. The first contains all summary statistics. The two CSVs preserve the signed comparisons at the original forecast origins and the exact steps used. The [revision checks](VERIFICATION.md#signed-gap-revision) explain the relationship between the 23-page paper, the 17-page supplement and the original full Windows verification.

After a successful level 1 or full level 3, run `python verification/pack_overleaf.py` to create `.runs/ARMA-EDM-Springer-LaTeX.zip`. The [Springer Nature template files](paper/springer/README.md) are included. The two standalone entries contain their own generated values, tables and formatted references. The script copies the three current figures from `paper/generated/figures/classic` as `Fig1.pdf`, `Fig2.pdf` and `Fig3.pdf`. The nine-file archive includes the README, the Springer Basic author–year style and a references.bib file containing the 43 records cited in the two documents. This command performs no upload.

In Overleaf, use pdfLaTeX and compile `main.tex` for the article and `ESM_1.tex` separately for Online Resource 1. For delivery, name the supplementary PDF `ESM_1.pdf`. The [current PDFs](paper/current/) are the Overleaf exports. Level 1 builds the two files in the parent directory, `paper/`. Font metrics and page breaks can vary by engine. In the second revision of 22 December, Theorem 4 and Corollary 1 appear on page 12, Section 7.4 starts on page 21 and Table 8 appears on page 22 in both builds. The proof starts on page 7 of the supplement. The numerical comparisons use the source fragments in `paper/reference` and the verified plot coordinates. See [figure reproduction](figures/README.md) for the plot-only command and earlier renderings.

## What each fit covers

| Experiment | Level 2 | Level 3 |
|---|---|---|
| Energy | 93 common monthly origins, local and frozen recursion checks, six seasonal fits | Daily and monthly searches, five validation windows, historical point reconstruction and monthly sensitivity |
| Simulation | Law M, panel index 0, library size 7, 54 origins | G, T, S, TS and M, all 32 panels per law and applicable library sizes |
| Microbiome | SA_X_0002, fold 0, h=1, k=7, 36 origins, eleven comparators | Eight rotating folds per target, all reported horizons and admissible sizes, short-library optimisation, matched historical, lag, time and boundary controls |

[Experiment details](experiments/README.md) explain which files contain each quantity and how to run a changed configuration. The YAMLs specify validation, delays, locality grids, half-lives, penalties, seeds, thresholds and sensitivities. Historical settings are the defaults. A changed setting defines an exploratory run. Publication checks continue to compare it to the original paper. Keep default YAMLs when reproducing the archived results.

## Time and hardware

Measurements used a Windows 11 PC with an Intel Core i5-12400F, 12 logical processors, approximately 32 GB RAM and one BLAS thread per process. The worker limit is ten by default. A worker limit does not parallelise a single serial fit. The Linux test used a local Debian container on the same host with a five-CPU quota. No GPU was used.

| Stage | Measured wall time |
|---|---|
| Windows level 1, clean checkout | 163.8 s, including 119.3 s for tables and audits, 25.4 s for graphics, 5.0 s for TeX and the remaining time for setup, extraction and hashes |
| Windows level 2, clean checkout | 57.1 s. Fits took 18.4 s for monthly energy, 5.1 s for law M and 20.8 s for microbial transfer. |
| Windows download into empty directories | 36 s for the 35 checked source files. Connectivity and upstream changes affect this step. |
| Linux level 1, XeLaTeX | 86 s in the final container check |
| Linux level 2 | 30 s to run and report all three failed comparisons |
| Full energy and simulation drivers alone | 115.2 s and 141.9 s, respectively, with five workers and prepared inputs |
| Original study, full level 3 on Windows, ten workers | 2,051.853 s (34 min 12 s), including 31.335 s for data retrieval. Total CPU time was 4.0194 hours. |

The [full verification](VERIFICATION.md#full-windows-run) reports all seven stages. This measurement used an empty download directory and a populated TeX cache. A separate document build and numerical checks overlapped part of the run. The worker count is an upper limit on each fitting pool. Timing will depend on the machine, network and load. The CPU total includes the process tree's user and kernel time.

To measure CPU time on Windows in a fresh checkout, run `python verification/measure_windows.py` in place of the level 3 command. It launches the same runner in a Windows Job Object and prints a JSON record on exit. The normal resume rules apply, so a cached run measures reuse. For a separate read-only audit after a complete run use `python verification/check_level3.py`. It verifies the manifest, all 35 source pins, the four inputs and every archived result file, including selection and validation records. It checks the exact pinned download vintage and will flag any later ONS revision even when the fitting runner has safely quarantined it.

## Inspect or resume a run

The runner prints the path to `.runs/<identifier>/manifest.json`. Each entry contains the Git revision, platform, Python freeze, configuration, seeds, worker limit, start time, elapsed time and output digests linked to that step. `.runs/latest-N.json` identifies the last successful workspace for a level. A failed run keeps the diagnostic JSON alongside the predictions and leaves the previous successful pointer alone. Inspect `entrega/codigo/verification-*.json` there. Do not run two writers against the same checkout.

The executable sources, configuration, input hashes, package versions and platform determine the workspace. Repeating the command verifies step outputs before reuse. Interrupted fits can resume from their original internal checkpoints. A damaged completed fit triggers a fresh workspace. Use `--force` to isolate a new run, including after an interrupted or uncertain checkpoint. To repeat a cold download use an empty raw cache in a new clone. The download command also accepts `--offline` for already verified raw files.

Candidate tables are written below the run folder. The regression check compares every complete result fragment against `paper/reference` before installing it into `paper/generated`. Figures have a separate coordinate check. Both documents must compile before installation. A failed comparison must be investigated and recorded in [KNOWN_DIFFERENCES.md](KNOWN_DIFFERENCES.md). Do not copy the candidate into the baseline. Use [MAP.md](MAP.md) to trace a surprising entry to the writer, input and experiment.
