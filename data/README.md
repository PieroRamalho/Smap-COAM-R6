# Measured study inputs and source checks

Run these commands from the repository root. They use the Python standard library.

| Command | Action |
|---|---|
| `python data/download.py --check` | Verify the four packaged files and all seven members of the microbial ZIP without network access. |
| `python data/download.py` | Fetch missing source files, verify hashes, rebuild the microbial input and audit the daily energy series. |
| `python data/download.py --offline` | Repeat the audit from a complete local raw cache. |
| `python data/download.py --only ons --strict-ons` | Require all 27 annual CSV hashes from the December audit. |
| `python data/download.py --only fujita` | Rebuild the measured microbial archive. |
| `python data/download.py --only ribeiro` | Prepare the separate historical comparison. |

A clean Windows run of the data step on 18 December 2026 took 36 seconds for 35 source files (4,173,374 bytes saved). Time depends on the network. [SHA-256 pins](sha256.json) cover every consumed file. [Rights and attribution](../DATA_LICENSES.md) apply to processed data and downstream products.

Raw data go to the ignored `data/raw/` directory. Audit outputs go to the ignored `data/rebuilt/` directory. Override these with `--raw` and `--out` for a fresh comparison, for example `python data/download.py --raw data/raw/new --out data/rebuilt/new`. The normal command reuses verified cached files. A damaged cache stops the program. The full report `audit.json` contains acquisition mode, timestamp and checksums. Single-source reports use `audit-<source>.json`. A rebuild leaves all tracked files intact. `stage_inputs(workdir)` verifies inputs and refuses to overwrite a different calculation input.

## Microbial communities

[Figshare v1](https://doi.org/10.6084/m9.figshare.20653440.v1) was published on 26 August 2022. We checked [its file catalogue](https://api.figshare.com/v2/articles/20653440/versions/1) and downloaded the seven required members on 18 December 2026. To avoid fetching 600,578,333 bytes, [fetch.py](fetch.py) reads the central directory and selected members of [Table.zip, file 36862509](https://ndownloader.figshare.com/files/36862509) by HTTP byte range. If a proxy blocks range requests, download that file to `data/raw/Table.zip` and run `python data/download.py --only fujita --offline`. Both routes verify each member's CRC and SHA-256 before processing. No R installation is needed.

| Version 1 member or input | Processing and output |
|---|---|
| `Table/sample_info.rds` | Decode time, replicate ID, treatment and missing flag from the hash-locked XDR frame into `sample_info.csv`. |
| `Table/for.mathematica/ra_base_all.rep_{SA,SB,SC,WA,WB,WC}.csv` | Keep the original ASV columns and decimal strings. Write six masked `abundance_<group>.csv` tables. |
| Frozen target panel | `processed/series_info.csv` keeps the original identifiers, treatment, set and order of the 45 retrospective targets. Only the first three fields of the study design file are retained. Its original SHA-256 was `df91b1bc925d2a64237c26fba813332a5ae2c1972757d6c4585b31e943d7d59f`. Membership is a design choice supplied with the repository. |

[prepare.py](prepare.py) joins by treatment, replicate and day. Of 5,280 sample positions across 6 treatments, 8 replicates and 110 days, 4,761 have `missing == "N"`. Keep a value only when the sample is present and its abundance finite. A measured zero remains zero. Missing cells remain blank, including all ASVs for a flagged sample. Forecast windows require the target and each requested lag. No interpolation or fitted value enters this input.

The seven derived CSVs form `processed/inputs.zip`. The ZIP contains no code, legacy series, fitted parameters or forecasts. Fixed metadata and stored entries give a stable hash across systems. [Member checksums](processed/inputs.sha256) cover the unpacked CSVs. The archive contains 645,455 finite observations including the non-target ASVs for the compositional comparator. Among the 45 target series, 35,869 measurements include 16,164 zeros. [Offline tests](../verification/test_data.py) compare all masked arrays with an independently computed digest of the original estimation inputs. The original mixed archive had SHA-256 `a3a6a82a1c142a3ac1321d42b68d6329ad8eb753e3447c3aa32ba70d63cea1e6`. The new container has SHA-256 `4c9c76e5b8177f91d52486579d2e271cabe73dcb868e34e6f6ed5c6fd50eb9e7`.

## Stored energy

The fixed study input [ear.csv](processed/ear.csv) contains the date and verified EAR percentage for the Southeast/Centre-West subsystem of the [ONS daily dataset](https://dados.ons.org.br/dataset/ear-diario-por-subsistema) as accessed on 12 October 2026. Taking the first two columns of the authors' historical `ear_vazao_ena_diario_2026-10-12.csv` (SHA-256 `68ca95115dcf9e050574813d83678dbde77bb9c7f8e5243f3628d93983d3c15b`) reproduces this file byte for byte. The series spans 9,782 consecutive dates from 1 January 2000 to 12 October 2026. Models divide percentages by 100. Monthly forecasts use the means of complete months through September 2026.

The independent download reads the 2000–2026 annual CSVs linked from the [catalogue](https://dados.ons.org.br/api/3/action/package_show?id=ear-diario-por-subsistema). Select `id_subsistema.strip() == "SE"`, use `ear_data` and `ear_verif_subsistema_percentual`, and restrict dates to the study period. The program checks for missing or duplicate days. It keeps published decimal values for the comparison. An updated service cannot be assumed to reconstruct the vintage. Every refit therefore uses the exact 12 October extract. The live reconstruction and the archived input have distinct filenames.

### Vintage audit on 18 December 2026

All 27 annual downloads matched that day's pins. The [annual report](ons-summary-2026-12-18.csv) compares the downloaded series with the study series, in percentage points of capacity. Differences equal downloaded minus study. Annual and full-period means include unchanged dates.

| Period | Numerical changes | Mean signed change (pp) | Mean absolute change (pp) | Largest absolute change (pp) |
|---|---:|---:|---:|---:|
| 1 January through 12 October 2026 | 285 of 285 | 0.052981754386 | 0.067435789474 | 0.1552 |
| Full study period | 9,150 of 9,782 | 0.001543617933 | 0.001965849172 | 0.1552 |

All 285 discrepancies exceeding 0.00001 pp fall in 2026. On 12 February 2026 the archived value was 53.1922% and the new value was 53.3474%. The 8,865 smaller differences through 2024 were at most 0.00000381 pp, compatible with changes in numerical precision. The 2025 data agree. These diagnostics identify source changes and do not quantify the effect of refitting on revised data.

| File | SHA-256 on 18 December 2026 |
|---|---|
| `processed/ear.csv` and `rebuilt/ear.csv` | `b5e2f287132a502c34574b2101e665ec348ea500be7d98e4cea5e1ef915356e8` |
| `rebuilt/ear-current.csv` | `07153c0f7142797ee12cd429639069c6befe99ce8aa63d961f905eb22c03c108` |
| `rebuilt/ons-differences.csv` | `d607bd09bd31446762957dc2a423a4522aba890a8beb579ed2832f42307b668f` |
| `rebuilt/ons-summary.csv` | `c39f674bb6de5e5702b0549c839df2e3b80de6226d01024834ebad5b6fe52bfa` |

If ONS expands or revises a file after this check, the tool records its observed hash, warns and quarantines that download under `raw/revisions/` for comparison only. `--strict-ons` returns an error after writing the report when an annual digest differs. A later vintage can only be studied as a separate experiment. A changed Figshare or Ribeiro file always stops the download.

## Historical energy comparison

[Ribeiro et al.](https://github.com/tatianefribeiro/ubxiiarma) provide `EAR_southeast_may01-2000_aug31-2019.csv` for the separate historical monthly comparison. The raw file was verified on 18 December 2026 against SHA-256 `0bcade80f1a7cf960b7c839b92d67de71af44b82749cb7c6e40af417042054f9`. It is downloaded to `raw/ribeiro.csv` only. The CSV contains monthly Southeast/Centre-West observations for May 2000 through August 2019. That check uses one forecast origin. The article's 93 rolling monthly targets use the daily ONS snapshot instead.
