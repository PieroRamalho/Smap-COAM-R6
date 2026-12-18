# Local-likelihood S-maps for proportions

**Unit-interval autoregression, moving-average terms and empirical dynamic modelling**  
Piero Ruzzi Ramalho and Diego Samuel Rodrigues

[Português](LEIA-ME.md) · [Reproduction guide](REPRODUCE.md) · [Result index](MAP.md) · [Verification](VERIFICATION.md) · [Known differences](KNOWN_DIFFERENCES.md)

How much does state weighting add once a forecast can already use the calendar and past errors? The study compares local and global models on simulated processes, measured microbial communities and stored hydroelectric energy. Compare losses within the same forecast origins. A negative relative change favours the first procedure.

[Manuscript](paper/reference/artigo/main.pdf) · [Online Resource 1](paper/reference/suplemento/ESM_1.pdf) · [Model and experiment guide](experiments/README.md)

## Reproduce the paper

From a fresh checkout with CPython 3.14.2 in an activated virtual environment and Tectonic or XeLaTeX on PATH, run the following commands from the repository root.

```console
python -m pip install -r environment/requirements.txt
python run_all.py --level 1
python run_all.py --level 2 --nproc 10
python -m pytest -q verification
```

Level 1 regenerates the two PDFs from the archived forecasts in minutes on Windows and Linux. Level 2 refits small samples and compares each origin with the archive. The Windows sample matched exactly. Native Linux refits failed the strict equivalence gate. [See the measured differences](KNOWN_DIFFERENCES.md) before interpreting a run. A full Windows run took 34 min 12 s and 4.02 CPU-hours. All 1,922,302 score entries matched exactly, including 27,112 finite-grid losses. See the [level 3 evidence](verification/evidence/windows-level3.json). For the full experiment, read the [download, time and storage notes](REPRODUCE.md) before running `python run_all.py --level 3 --nproc 10`.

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
| [figures](figures/README.md) | Three article figures and six separately generated redesigns |
| [verification](verification/) | Automated tests, individual-field checks and previous audit reports |
| [protocol](protocol/HISTORY.md) | Local protocols, hypotheses, later sensitivity checks and changes across versions |
| [archive](archive/) | Superseded submission layouts and the previous GitHub snapshot. The active build reads neither. |

The [MIT proposal](LICENSE) covers the authors' software. [Data and third-party terms](DATA_LICENSES.md) are separate. Cite the exact commit using [CITATION.cff](CITATION.cff). The [proposed Data and code paragraph](protocol/DATA_AND_CODE.md) awaits the authors' approval. No public release or DOI is claimed.
