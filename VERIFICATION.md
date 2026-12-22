# Verification record, 18 December 2026

The [signed-gap revision](#signed-gap-revision) has separate verification below. The following results refer to the original reference manuscript [bd7a991](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d). The executable revision tested after the checkpoint changes was [6ac6923](https://github.com/PieroRamalho/Smap-COAM-R6/tree/6ac6923d87abd72a4956ad1c72a9221d6fe22144). Subsequent documentation and evidence do not change the numerical code. The earlier clean Windows run was performed by a different AI agent from the one integrating the runner. This is an internal check. No external replication or author approval is implied.

## Results

| Check | Clean Windows, final code | Clean Linux, final code |
|---|---|---|
| Level 1 | Pass, 145.632 s | Pass, 86 s |
| Table and macro comparison | 19 complete TeX fragments, 170 commands, 14 empirical tables, 761 fields containing digits | Same comparison passed |
| Graphics | All 16 plot inputs matched after normalising line endings. The three original PDF streams matched after removing time and offset metadata. Six alternate figures were regenerated. | All 16 input comparisons passed, 10 identical after newline normalisation. Drawing streams differ. |
| Manuscript and supplementary resource | 21 and 16 pages. Text, dimensions and every RGB render at 144 dpi matched the references. | XeLaTeX compiled 21 and 16 pages. No claim of exact rendering equivalence. |
| Level 2 | Pass, 62.611 s. All 3,999 origins-by-model CRPS entries matched exactly. | **Fail**, 30 s. 1,816 scores outside the relative tolerance and 19 generated targets differing at floating-point precision. |
| Test suite | 26 passed in 50.69 s, 51.677 s elapsed including startup | The strict equivalence checks fail in this environment. The full pytest suite was not run on Linux. |
| Repeat level 2 | 7.465 s for a hash-verified restart. All three fits reused. | Failed fits cannot be reused as successful runs. |

[Windows level 1 evidence](verification/evidence/windows-level1.json) · [Windows level 2 evidence](verification/evidence/windows-level2.json) · [Linux comparison evidence](verification/evidence/linux-level2.json) · [Discrepancies and interpretation](KNOWN_DIFFERENCES.md)

### Windows procedure

The host was Windows 11 build 26300 on an Intel Core i5-12400F with 12 logical processors and 31.86 GiB RAM. Python 3.14.2, Tectonic 0.17.0+20260731, a pre-existing TeX bundle and a separate Python virtual environment were used. Wheels were downloaded from PyPI and installed into that environment from a local wheel directory. There were no global package changes.

The commands below use the local folder names from the verification run. `Smap-COAM-reproducao` was the dedicated Git checkout, and `build` was its sibling. The Tectonic variables point to a pre-existing offline cache and a local Fontconfig configuration. See [REPRODUCE.md](REPRODUCE.md) for a new installation without these machine-specific resources.

```powershell
git clone --no-local --branch reproducao Smap-COAM-reproducao build/repro-windows
python -m pip download --only-binary=:all: -d build/repro-wheels -r build/repro-windows/environment/requirements.txt
python -m venv build/repro-venv
build/repro-venv/Scripts/python.exe -m pip install --no-index --find-links build/repro-wheels -r build/repro-windows/environment/requirements.txt
build/repro-venv/Scripts/python.exe -m pip check
$env:TECTONIC_CACHE_DIR = "$env:LOCALAPPDATA\TectonicProject\Tectonic\cache"
$env:FONTCONFIG_FILE = (Resolve-Path build/r7tex/fonts.conf).Path
$env:SMAP_TECTONIC_CACHED = "1"
$env:PYTHONUTF8 = "1"
$env:PYTHONUNBUFFERED = "1"
Push-Location build/repro-windows
../repro-venv/Scripts/python.exe run_all.py --level 1 --nproc 10
../repro-venv/Scripts/python.exe run_all.py --level 2 --nproc 10
../repro-venv/Scripts/python.exe -m pytest -q verification
git status -sb
Pop-Location
```

The independent clean-clone check on [5c7ef57](https://github.com/PieroRamalho/Smap-COAM-R6/tree/5c7ef57e07ec5d8862d9844aa1645759fe118cf8) took 163.794, 57.078 and 50.337 seconds respectively. All 24 then-existing tests passed. Fourteen pandas deprecation warnings concerned index integrity checking. The final code checks uniqueness explicitly. Two further tests cover checkpoint invalidation and the result index. The two verifications used identical dependency pins. PyMuPDF 2.1 was used outside the fitting environment for a separate PDF comparison. The comparison checked text, page rectangles and hashes of rasterised pages, independent of PDF timestamps and document IDs.

After the added checks, a second fresh checkout was created from a Git bundle. It used the isolated environment above. Both checkouts had a clean Git status after execution.

```powershell
git -C Smap-COAM-reproducao bundle create ../build/repro-linux.bundle reproducao
git clone --branch reproducao build/repro-linux.bundle build/validate-win
$env:PYTHONDONTWRITEBYTECODE = "1"
Push-Location build/validate-win
../repro-venv/Scripts/python.exe run_all.py --level 1 --nproc 10
../repro-venv/Scripts/python.exe run_all.py --level 2 --nproc 10
../repro-venv/Scripts/python.exe -m pytest -q verification
../repro-venv/Scripts/python.exe run_all.py --level 2 --nproc 10
git status -sb
Pop-Location
```

### Linux procedure

The test used an isolated Debian container on the same host, a read-only Git bundle, no network at runtime and a five-CPU quota. The Python image digest was `sha256:1a3c6dbfd2173971abba880c3cc2ec4643690901f6ad6742d0827bae6cefc925`. These commands reproduce the check from the outer Windows test directory. The actual run also printed diagnostic JSON and compared the fit choices after the two commands. Start a new container for a clean repeat.

```powershell
docker build --tag smap-coam-reproduction:local Smap-COAM-reproducao/environment
$p = (Resolve-Path -LiteralPath 'build/repro-linux.bundle').Path
docker run --rm --network none --cpus 5 --mount "type=bind,source=$p,target=/ref.bundle,readonly" smap-coam-reproduction:local sh -c 'git clone -q --branch reproducao /ref.bundle /tmp/test && cd /tmp/test && git rev-parse HEAD || exit 2
python run_all.py --level 2 --nproc 10
fits=$?
python run_all.py --level 1 --nproc 10 || exit 2
cat .runs/l2-*/entrega/codigo/verification-*.json
exit "$fits"'
```

The second command was intentionally run even after the first failed. It starts from the archived predictions and does not consume the refits. This cleanly distinguishes reconstruction of the manuscript from the strict equivalence of numerical estimation.

### Coverage and exclusions

A cold source fetch with the flags `--raw build/rep-data/test-upstream --out build/rep-data/test-rebuilt --strict-ons` checked 35 hashes in 36 s. An offline repeat verified the rebuilt inputs. See [data notes](data/README.md). Windows full-driver checks separately reproduced 250,560 simulation scores and 78,114 energy scores, including the alternative validation windows. The full microbial screening matched 1,800 folds, 13,156 candidates and 1,122,442 partition rows. Additional short-library, lag, boundary and optimiser checks were exercised on a separate fold. See [experiment checks](experiments/README.md).

The original history used for matched comparisons and the dated ONS series remain explicit inputs. The [field exception register](verification/exceptions.md) lists fixed definitions and text outside the numerical checks.

## Full Windows run

On 18 December 2026 we used a clean checkout of [fa7a59f](https://github.com/PieroRamalho/Smap-COAM-R6/tree/fa7a59f42615e8b05c984b25e70732b626c2dc8d), the isolated Python environment above and the same i5-12400F. There were no tracked edits. The process started at 10:20:56 UTC and finished at 10:55:08 UTC. A first isolated attempt stopped at DNS resolution before downloading any source. The timed attempt had network access, an empty raw directory and no completed stages to reuse. An existing TeX bundle was made available before compilation. Separate analysis and a document build shared the machine during part of the run.

```powershell
git clone --no-local --branch reproducao Smap-COAM-reproducao build/l3w
$env:TECTONIC_CACHE_DIR = "$env:LOCALAPPDATA\Tectonic\Tectonic\cache"
$env:FONTCONFIG_FILE = (Resolve-Path build/r7tex/fonts.conf).Path
$env:SMAP_TECTONIC_CACHED = "1"
$env:PYTHONUTF8 = "1"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
Push-Location build/l3w
../repro-venv/Scripts/python.exe run_all.py --level 3 --nproc 10
Pop-Location
build/repro-venv/Scripts/python.exe -B Smap-COAM-reproducao/verification/check_level3.py --root build/l3w
```

The checkout was made while the branch pointed to fa7a59f. To repeat that exact checkout later, select the linked commit in a fresh clone. The measured Python command ran under a Job Object timer. The [portable Windows wrapper](verification/measure_windows.py) reproduces the timing method using the caller's TeX environment. The run consumed 12,637.171875 user seconds and 1,832.828125 kernel seconds across the process tree, totalling 14,470 CPU seconds (4.0194 CPU-hours). Wall time was 2,051.853 seconds, with exit status zero and no remaining processes. Timings exclude the independent audit and PDF comparison.

| Stage | Seconds | Check |
|---|---:|---|
| Download and prepare | 31.335 | 35 source hashes and four rebuilt inputs matched. The study retained the 12 October ONS vintage. |
| Energy | 101.480 | 78,114 scores, including the five validation windows and the seasonal comparisons |
| Simulation | 81.992 | 250,560 scores for 288 panel and library combinations under five laws |
| Microbiome | 1,723.946 | 1,593,628 scores across the main fits, eleven comparators, short-library refits and sensitivity analyses |
| Tables | 81.138 | All 19 TeX fragments, 170 commands and 761 digit-bearing fields in 14 empirical tables passed |
| Figures | 19.070 | 16 input files identical after newline normalisation, three original drawing streams matched and six alternative designs generated |
| Documents | 3.751 | Article and supplement compiled. All 21 and 16 pages matched the reference in text, dimensions and pixels at 144 dpi. |
| Other work | 9.141 | Setup, reference extraction, bookkeeping and timer overhead |

[Machine-readable evidence](verification/evidence/windows-level3.json) includes all 31 comparisons, per-stage digests or counts and process timing. There were 1,895,190 integral CRPS entries and 27,112 S39 grid losses. Every paired target matched and the largest absolute score difference was zero. These entries include repeated models at shared origins. The full run used 1,781 eligible microbial fits, 1,068 comparator folds covering 40,048 paired origins and 713 short-library checks.

A separate [file audit](verification/check_level3.py) matched 5,558 of 5,562 files byte for byte. Three CSVs contain measured durations. Their remaining fields matched exactly. The fourth CSV contains the historical monthly response locally. Its 30 responses matched the verified source and every retained field matched the distributed CSV. All 1,375 NPZ files matched. This verifies the Windows calculation. The Linux results above remain unresolved.


## Signed-gap revision

A separate Windows checkout of [6b98ff8](https://github.com/PieroRamalho/Smap-COAM-R6/tree/6b98ff827cc66081378b7923dd15be3fb375d1f5) used the same virtual environment and the populated TectonicProject cache. The fitting code and archived forecasts are unchanged. The [numerical evidence](verification/evidence/windows-delta.json) identifies the commands' inputs, stage times, score diagnostics, display precision and hashes. The preliminary [plan](protocol/DELTA-2026-12-18.md) was committed at 9cd9547 before the new microbial calculations.

```powershell
git -C build/delta bundle create ../delta-science.bundle delta-smap
git clone --branch delta-smap build/delta-science.bundle build/delta-check
$env:TECTONIC_CACHE_DIR = "$env:LOCALAPPDATA\TectonicProject\Tectonic\cache"
$env:FONTCONFIG_FILE = (Resolve-Path build/r7tex/fonts.conf).Path
$env:SMAP_TECTONIC_CACHED = "1"
$env:PYTHONUTF8 = "1"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
Push-Location build/delta-check
../repro-venv/Scripts/python.exe run_all.py --level 1 --nproc 10
../repro-venv/Scripts/python.exe run_all.py --level 2 --nproc 10
../repro-venv/Scripts/python.exe -m pytest -q verification
Pop-Location
```

Level 1 regenerated all 23 fragments, including 194 commands and 809 digit-bearing cells in 16 empirical tables. All 19 earlier fragments retained their original hashes after newline normalisation. The 23 article and 17 supplement pages matched the revised references in text, page geometry and pixels at 144 dpi. Level 2 matched all 3,999 scores exactly. All 33 tests passed in 47.66 seconds. The checkout remained clean.

The single timed full run above predates this addition. The new calculations were also run directly on its freshly fitted one-day predictions in a separate output directory. All three diagnostic files (delta.json, delta_fixed.csv, delta_local.csv) were byte-identical to the clean level 1 outputs. A separate implementation checked the node differences, sign counts and the tiny-step derivative by the midpoint rule. The four additional fragments generated from these calculations matched the revised reference. This links the extension to the full refit without timing a second full run. No new Linux equivalence claim is made.

The six-file Overleaf package was compiled independently. Both documents had the same pagination as the modular build and the online compiler reported zero errors and zero warnings. A source export matched the package byte for byte, with all unrelated project files preserved.

## Springer Nature layout, 18 December 2026

The layout revision follows the signed-gap and figure revisions. The forecasts, the 23 reference fragments and the estimation code are unchanged. The two [PDFs archived on 18 December](https://github.com/PieroRamalho/Smap-COAM-R6/tree/e41d6ec9b6e6f34ae55eb0c82b24ac22ab136581/paper/current) are the unmodified pdfLaTeX exports from Overleaf. The earlier PDFs in `paper/reference/` remain available for comparison.

On Windows, the study environment with a populated TeX cache ran the following commands.

```powershell
$env:SMAP_TECTONIC_CACHED = "1"
python run_all.py --level 1
python -m pytest -q verification/test_figures.py verification/test_numbers.py verification/test_delta.py verification/test_formulae.py
python verification/pack_overleaf.py
```

Tables took 123.197 s, graphics 23.543 s and typesetting 4.385 s. All 23 selected tests passed. The run checked all 16 plot inputs. Both documents compiled locally and in Overleaf with 29 and 25 pages respectively. The Tectonic log recorded vertical underfill. No overflowing boxes, missing characters or unresolved references were detected. No estimation was repeated in this layout check.

The independent source package contains eight files. Both standalone entries compiled with Tectonic. All 54 pages matched the corresponding modular Tectonic renders pixel for pixel at 144 dpi. After export from Overleaf, the two LaTeX files, three figures, README and bibliography style matched the generated package byte for byte. The class file differed only in line endings. The 37 pre-existing project files outside the updated entries were preserved. Both engines produced the same multiset of signed decimal strings with at least two decimal places in each PDF, covering 270 occurrences in the article and 332 in the supplement. This check complements the full precision checks on the generated source fragments.

| Overleaf export | SHA256 |
| --- | --- |
| main.pdf | 48861c1885b204290e446bd996cfe868a32f716073220ba73eeb84f2db83f8cc |
| ESM_1.pdf | d82718f236f24183f5d64d7b3e7673521e65dd83075b0849ed86465fc11cdf8e |

## Methodological revision and Overleaf exports, 22 December 2026

The revised [manuscript](https://github.com/PieroRamalho/Smap-COAM-R6/blob/1da20e64b8c25755b8f69dafc4a961f07e5026fd/paper/current/main.pdf) and [Online Resource 1](https://github.com/PieroRamalho/Smap-COAM-R6/blob/1da20e64b8c25755b8f69dafc4a961f07e5026fd/paper/current/ESM_1.pdf) describe the information available to each forecaster, clarify the role of residuals and report sensitivity to the treatment of boundary values and the choice of validation period. The reference fragments, estimation code and figures are unchanged.

Before replacing the archived exports, a Windows level 1 run with Tectonic took 186.229 s for the tables, 43.754 s for the figures and 8.237 s for typesetting. The 31 tests in the seven modules below passed. They included regression checks on 194 macros and 809 numeric cells in 16 tables. The audit tests check the comparison code. No new level 2 or level 3 refit was required for this text revision.

```powershell
$env:SMAP_TECTONIC_CACHED = "1"
python run_all.py --level 1
python -m pytest -q verification/test_figures.py verification/test_numbers.py verification/test_delta.py verification/test_formulae.py verification/test_data.py verification/test_level3_audit.py verification/test_runner.py
python verification/pack_overleaf.py
```

The independent and modular Tectonic builds rendered identically at 110 dpi on all 55 pages. The Overleaf source export contained 43 files. Only `main.tex`, `ESM_1.tex` and `README.md` changed. Seven of the eight files in the standalone package matched the exported files byte for byte. The Springer class differed only in line endings.

The PDFs for that revision are the unmodified Overleaf exports. Both engines produced 30 pages for the article and 25 for the supplement. The multisets of signed decimal strings with at least two decimal places matched across engines, with 268 occurrences in the article and 332 in the supplement. The replacement of the archived PDFs changes the source fingerprint used by the runner.

The SHA256 digest of `paper/current/main.pdf` is `1451372d6cebbbbea032a5172a65a9b014ca631a2b221fd2286f73509e261c44`. The digest of `paper/current/ESM_1.pdf` is `74f20c4ed56639b0acbfa66e46ad1e40cb893c43f66cc49c7815776fe512e304`.

## Second editorial revision, 22 December 2026

The [article](paper/current/main.pdf) and [supplement](paper/current/ESM_1.pdf) use the Springer Basic author–year style. The presentation of the forecast contrasts, theorem assumptions, scoring diagnostics and numerical conventions changed. The study design, fitted results, reference fragments and figure data were held fixed.

On Windows, level 1 took 280.642 s for the tables, 70.007 s for the figures and 13.708 s for typesetting with Tectonic. The regression check matched all 23 files, 194 macros and 809 numeric cells. The figure check covered 16 input files. The first test run flagged the old package specification, which still expected the previous bibliography style and omitted the bibliography database. The updated test checks the exact package members, matches every citation to its embedded bibliography and compares their union with the 43 keys in the BibTeX file. All 31 tests passed in 34.45 s after this change.

```powershell
$env:SMAP_TECTONIC_CACHED = "1"
python run_all.py --level 1 --nproc 10
python -m pytest -q verification/test_figures.py verification/test_numbers.py verification/test_delta.py verification/test_formulae.py verification/test_data.py verification/test_level3_audit.py verification/test_runner.py
python verification/pack_overleaf.py
```

The standalone archive contains nine files. Each entry compiled in a separate run of pdfTeX 1.40.26 on Linux. We ran the following commands three times each from the extracted archive. The final logs contained no unresolved references, missing characters or overfull boxes. The disabled shell escape warning from epstopdf was expected. One bibliography paragraph was underfull.

```sh
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error ESM_1.tex
```

In the Overleaf export, 40 of 43 existing files were unchanged. Only the two LaTeX entries and README were replaced. The two new files are sn-basic.bst and references.bib. Eight package members matched exactly, and sn-jnl.cls differed only by line endings. The two Overleaf exports (pdfTeX 1.40.29), the local pdfLaTeX build and the modular Tectonic build have 31 and 25 pages. Signed decimal strings with at least two decimal places matched as multisets before the reference lists, with 225 occurrences in the article and 328 in the supplement. Including the references gives 277 and 332 after joining a line break within the DOI 10.1007/s40314-023-02513-5 in the Tectonic output. Both ORCID links were checked in each Overleaf export.

The tests above preceded replacement of the two archived PDFs. This changes the runner fingerprint. No estimation was repeated for the text revision. The earlier [platform differences](KNOWN_DIFFERENCES.md) remain relevant.

| Overleaf export | SHA256 |
| --- | --- |
| paper/current/main.pdf | 05e0856add036bd711dbc04cf666ac61fec2120967d109ab74a077025e351fa4 |
| paper/current/ESM_1.pdf | 9d2a94856fd7d7656adb2314fc33f87151fc340f5fea29a1a5273fefba9d7bc8 |
