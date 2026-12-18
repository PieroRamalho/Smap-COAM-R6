# Reproduce the manuscript and Online Resource 1

The reference is [bd7a991](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d). Use level 1 to regenerate the published-precision values. Use levels 2 and 3 to test estimation. The current Linux refit does **not** pass the 10⁻¹⁰ relative tolerance. The Windows test does. See [verification](VERIFICATION.md) and [differences](KNOWN_DIFFERENCES.md).

## Setup

Clone the branch while it is under review. Access to this private project is required until the authors release it.

```console
git clone --branch reproducao https://github.com/PieroRamalho/Smap-COAM-R6.git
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
| `python run_all.py --level 1` | Regenerate and compare 19 LaTeX fragments. Recompute plot inputs. Render three original and six alternative figures. Compile `paper/main.pdf` and `paper/ESM_1.pdf`. |
| `python run_all.py --level 1 --only tables` | Regenerate numeric fields and run the paired audits. Stop before drawing. |
| `python run_all.py --level 1 --only figures` | Run through the drawing stage, including its table dependencies. |
| `python run_all.py --level 1 --only paper` | Run all dependencies and typeset both documents. Completed steps with valid hashes are reused. |
| `python run_all.py --level 2 --nproc 10` | Fit the three slices and check 3,999 scores. See the platform limits above. |
| `python data/download.py --strict-ons` | Optional independent retrieval and validation of 35 source files. Checks the current ONS files against the recorded download vintage. |
| `python run_all.py --level 3 --nproc 10` | Retrieve or verify sources, rebuild inputs, run the experiments, compare with the reference, then regenerate the paper if all gates pass. |
| `python -m pytest -q verification` | Test formulae, inputs, regression, provenance, rendering and per-origin equivalence. With no prior run, tests may start the required stages. |

For a single experiment append `--only energy`, `--only simulation` or `--only microbiome` to level 2 or 3. Level 3 with a single target stops after the fit checks. The isolated simulation needs no download. The empirical levels use the [processed snapshots](data/README.md). A current download cannot reconstruct the exact October ONS values. Full reproduction deliberately retains this series and the earlier result subset used as a historical control. Level 3 requires the research repository as well as the public sources. It does not attempt to refit superseded manuscripts.

## What each fit covers

| Experiment | Level 2 | Level 3 |
|---|---|---|
| Energy | 93 common monthly origins, local and frozen recursion checks, six seasonal fits | Daily and monthly searches, five validation windows, historical point reconstruction and monthly sensitivity |
| Simulation | Law M, panel index 0, library size 7, 54 origins | G, T, S, TS and M, all 32 panels per law and applicable library sizes |
| Microbiome | SA_X_0002, fold 0, h=1, k=7, 36 origins, eleven comparators | Eight rotating folds per target, all reported horizons and admissible sizes, short-library optimisation, matched historical, lag, time and boundary controls |

[Experiment details](experiments/README.md) explain which files contain each quantity and how to run a changed configuration. The YAMLs specify validation, delays, locality grids, half-lives, penalties, seeds, thresholds and sensitivities. Historical settings are the defaults. A changed setting defines an exploratory run. Publication checks continue to compare it to the original paper. Keep default YAMLs when reproducing the archived results.

## Time and hardware

Measurements used a Windows 11 PC with an Intel Core i5-12400F, 12 logical processors, approximately 32 GB RAM and one BLAS thread per process. The worker limit is ten by default. A worker limit does not parallelise a single serial fit. The Linux test used a local Debian container on the same host with a five-CPU quota. No GPU was used.

| Stage | Observed or estimated wall time |
|---|---|
| Windows level 1, clean checkout | 163.8 s, including 119.3 s for tables and audits, 25.4 s for graphics, 5.0 s for TeX and the remaining time for setup, extraction and hashes |
| Windows level 2, clean checkout | 57.1 s. Fits took 18.4 s for monthly energy, 5.1 s for law M and 20.8 s for microbial transfer. |
| Windows download into empty directories | 36 s for the 35 checked source files. Connectivity and upstream changes affect this step. |
| Linux level 1, XeLaTeX | 86 s in the final container check |
| Linux level 2 | 30 s to run and report all three failed comparisons |
| Full energy and simulation drivers alone | 115.2 s and 141.9 s, respectively, with five workers and prepared inputs |
| Full level 3 | **Estimate only** of 35–65 min with ten workers. Budget roughly 4–5 worker-hours. Exact CPU-hours and end-to-end elapsed time have not been measured. |

The level 2 timings include process startup and cannot simply be multiplied by the number of folds. The original timing records give 4,008 s of microbial fitting, 7,037 s of comparator work, 409 s of short controls, 755 s of simulation and 217 s of direct energy and window studies. These sum to 3.45 worker-hours of elapsed task time. Allow additional time for the sensitivity fits, serial execution, aggregation, validation and I/O. The 35–65 minute estimate assumes roughly five to eight effective concurrent workers during the parallel phases. Worker elapsed time can include waits and is not measured CPU time. The complete microbial refit remains unverified in this branch.

## Inspect or resume a run

The runner prints the path to `.runs/<identifier>/manifest.json`. Each entry contains the Git revision, platform, Python freeze, configuration, seeds, worker limit, start time, elapsed time and output digests linked to that step. `.runs/latest-N.json` identifies the last successful workspace for a level. A failed run keeps the diagnostic JSON alongside the predictions and leaves the previous successful pointer alone. Inspect `entrega/codigo/verification-*.json` there. Do not run two writers against the same checkout.

The executable sources, configuration, input hashes, package versions and platform determine the workspace. Repeating the command verifies step outputs before reuse. Interrupted fits can resume from their original internal checkpoints. A damaged completed fit triggers a fresh workspace. Use `--force` to isolate a new run, including after an interrupted or uncertain checkpoint. To repeat a cold download use an empty raw cache in a new clone. The download command also accepts `--offline` for already verified raw files.

Candidate tables are written below the run folder. The regression check compares every complete result fragment against `paper/reference` before installing it into `paper/generated`. Figures have a separate coordinate check. Both documents must compile before installation. A failed comparison must be investigated and recorded in [KNOWN_DIFFERENCES.md](KNOWN_DIFFERENCES.md). Do not copy the candidate into the baseline. Use [MAP.md](MAP.md) to trace a surprising entry to the writer, input and experiment.
