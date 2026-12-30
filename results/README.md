# Archived forecasts and derived data

Each ZIP preserves the internal paths expected by the experiment code. The runner checks the SHA-256 of each ZIP and [index.json](index.json) against [SHA256SUMS](SHA256SUMS). The index contains a separate digest for each of 6,149 files. Extracted references never serve as fit outputs in levels 2 and 3. Logged runtimes, historical worker schedules and compressed containers need not reproduce byte for byte.

| Package | Data in the run tree |
|---|---|
| design.zip | Fold definitions, origin masks, delay screening, timings and the original short-library diagnostic. The aggregate is recomputed by exports/extract.py. |
| microbiome.zip | All origin losses and choices, with prediction arrays, validation and test records for the seven-replicate panels. Smaller libraries are in the combined tables. |
| short.zip | Extended optimisation for the short-library control, scores and choices. |
| comparators.zip | Origin scores and validation choices for eleven comparison methods. The large per-draw simulation caches are recreated during refits. |
| simulation.zip | Five laws, including panel-level forecast parameters, test and selection records, and the control with a bounded state. |
| last.zip | Main microbial scores when the last observed value replaces the beta ARMA imputation. |
| none.zip | Main microbial scores and choices without imputation, where every delay vector with a missing coordinate is discarded. |
| floor.zip | Panel scores of the simulation with and without the lower limit of the beta likelihood. |
| energy.zip | Daily and monthly direct forecasts, local recursion, seasonal fits, validation windows and the historical cumulative errors. The historical response column has been removed. |
| boundary.zip | Paired one-day forecasts under alternative lag, boundary and time specifications, with indicators of zeros, and the same controls at three and seven days, and the check of the imputed values on hidden days. |

The [historical bridge](../experiments/microbiome/bridge/history.zip) contains 47 derived CSVs used only for comparisons to earlier procedures. [Source and licence notes](../DATA_LICENSES.md) apply. No auxiliary transfer service is required. The largest compressed result file is below 24 MB.

`python results/pack.py <workspace>` rebuilds the archives, the index and the digests from a finished run. The microbial fits of 22 December ran on Linux with SciPy 1.15.3. The fits without imputation were repeated there on 30 December, for the ZIB families and seven reference replicates. The simulation without the lower limit of the likelihood ran there on the same day. The energy and main simulation fits are those of 18 December, on Windows.
