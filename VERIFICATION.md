# Verification record, 18 December 2026

Reference manuscript [bd7a991](https://github.com/PieroRamalho/Smap-COAM-R6/tree/bd7a991cb2acc8dfee65d702251d2e23b917696d). The executable revision tested after the checkpoint changes was [6ac6923](https://github.com/PieroRamalho/Smap-COAM-R6/tree/6ac6923d87abd72a4956ad1c72a9221d6fe22144). Subsequent documentation and evidence do not change the numerical code. The earlier clean Windows run was performed by a different AI agent from the one integrating the runner. This is an internal check. No external replication or author approval is implied.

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

The entire level 3 sequence, including all microbial refits, has not been timed or certified end to end. The [time budget](REPRODUCE.md#time-and-hardware) is estimated. The original history used for matched comparisons and the dated ONS series remain explicit inputs. The [field exception register](verification/exceptions.md) lists fixed definitions and text outside the numerical gate.
