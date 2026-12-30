# Local-likelihood S-maps for proportions

**Unit-interval autoregression, moving-average terms and empirical dynamic modelling**  
Piero Ruzzi Ramalho and Diego Samuel Rodrigues

[Português](LEIA-ME.md) · [Reproduction guide](REPRODUCE.md) · [Result index](MAP.md) · [Verification](VERIFICATION.md) · [Known differences](KNOWN_DIFFERENCES.md)

How much does state weighting add once a forecast can already use temporal weighting and past errors? The study compares local and global models on simulated processes, measured microbial communities and stored hydroelectric energy. Compare losses within the same forecast origins. A negative relative change favours the first procedure.

[Manuscript](paper/current/main.pdf) · [Online Resource 1](paper/current/ESM_1.pdf) · [Model and experiment guide](experiments/README.md)

Both Overleaf PDFs use the [Springer Nature template](paper/springer/README.md). The [source package instructions](REPRODUCE.md#signed-gap-diagnostics-and-overleaf-sources) explain how to compile the article and supplement separately. The fragments in paper/reference are the baseline of the numerical checks.

## Revision of 30 December 2026

- The text separates the global ARMA, which is estimated by recursion, from the local fits with fixed errors, and states what Theorem 1 excludes ([list of additions](protocol/REVIEW-2026-12-30.md)).
- New results from archived forecasts: standard errors of the simulated differences (Table S7), resampling intervals for stored energy (Tables 10 and S14) and the effect of the representation of zeros on the other comparisons (Section 7.6).
- The microbial study was repeated without imputation (Table S4). The gain of state weights remains. The gain of past errors in the global model at one day does not.
- The rule that selected the 45 series is documented and tested (Table S1).

## Revision of 22 and 23 December 2026

- Missing delayed values are imputed with a zero-inflated beta ARMA(2,1) estimated from the library ([protocol](protocol/IMPUTATION-2026-12-22.md)). All microbial results were computed again.
- Two controls were added ([protocol](protocol/CONTROLS-2026-12-22.md)). With indicators of zeros in the predictor, the gain of state weights disappears at one and seven days and is small at three days (Section 7.5, Tables S11 and S12). With a bounded state, the simulated laws no longer collapse to zero (Table S6).
- Every table and every computed number of both documents comes from the archived forecasts. Refits on another machine are accepted by an explicit [agreement rule](KNOWN_DIFFERENCES.md#agreement-between-machines).

## Signed-gap revision

[Theorem 2 and Corollary 1](paper/current/main.pdf) relate the gap to a moving probability of zero to the accuracy of a local score comparison. [Section 7.7](paper/current/main.pdf) distinguishes the ranking of fitted models from a small perturbation of the fitted zero mass. The [supplement](paper/current/ESM_1.pdf) contains the proofs and sensitivity analysis. The [protocol](protocol/DELTA-2026-12-18.md) records the exploratory design. [Revision checks](VERIFICATION.md#signed-gap-revision) cover all four additional LaTeX fragments.

## Reproduce the paper

From a fresh checkout with CPython 3.14.2 in an activated virtual environment and Tectonic or XeLaTeX on PATH, run the following commands from the repository root.

```console
python -m pip install -r environment/requirements.txt
python run_all.py --level 1
python run_all.py --level 2 --nproc 10
python -m pytest -q verification
```

Level 1 regenerates the two PDFs from the archived forecasts in minutes on Windows and Linux. Level 2 refits small samples and compares each origin with the archive. A refit agrees with the archive when at most 0.2% of the scores move by more than 2e-5 and no mean by more than 5e-6. [See the measured differences](KNOWN_DIFFERENCES.md) before interpreting a run. The full Windows run of the original study took 34 min 12 s and 4.02 CPU-hours. All 1,922,302 score entries matched exactly, including 27,112 finite-grid losses. See the [level 3 evidence](verification/evidence/windows-level3.json). For the full experiment, read the [download, time and storage notes](REPRODUCE.md) before running `python run_all.py --level 3 --nproc 10`.

## Repository map

| Location | Purpose |
|---|---|
| [environment](environment/) and [config](config/) | Tested package pins, Python version, Linux image recipe, experiment settings |
| [src/smaplocal](src/smaplocal/) | Unit-interval likelihoods, residual filters, neighbourhoods, CRPS and model selection |
| [experiments](experiments/) | Simulation, microbial transfer, eleven comparators, energy and sensitivity runs |
| [data](data/README.md) | Verified measured inputs, public source retrieval and the frozen ONS series |
| [results](results/README.md) | Compressed origin scores, prediction parameters and SHA-256 index |
| [exports](exports/) | Aggregation, resampling, numerical checks and LaTeX writers |
| [paper](paper/) | Article and supplement sources, immutable reference outputs and PDF builder |
| [figures](figures/README.md) | Three current figures, their earlier versions and six separate redesigns |
| [verification](verification/) | Automated tests, individual-field checks and previous audit reports |
| [protocol](protocol/HISTORY.md) | Local protocols, hypotheses, later sensitivity checks and changes across versions |
| [archive](archive/) | Superseded submission layouts, the previous GitHub snapshot and the [theory of the discarded penalty](archive/penalty/properties.tex). The active build reads none of them. |

The [MIT proposal](LICENSE) covers the authors' software. [Data and third-party terms](DATA_LICENSES.md) are separate. Cite the exact commit using [CITATION.cff](CITATION.cff). The [proposed Data and code paragraph](protocol/DATA_AND_CODE.md) awaits the authors' approval, and so does the licence. No DOI has been issued.
