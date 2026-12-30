# Data sources and attribution

The software licence in this repository applies to the authors' code. Keep the following credits and the descriptions of changes with redistributed data or figures. The raw download cache is outside version control. Access and checks below were verified on 18 December 2026.

## Microbial communities

Hiroaki Fujita, Masayuki Ushio, Kenta Suzuki, Masato S. Abe, Masato Yamamichi, Koji Iwayama, Ibuki Hayashi, Keitaro Fukushima, Shinji Fukuda, E. Toby Kiers and Hirokazu Toju (2022). *Alternative stable states, nonlinear behavior, and predictability of microbiome dynamics*. Figshare, version 1. [Dataset DOI](https://doi.org/10.6084/m9.figshare.20653440.v1).

The [DataCite record for this exact DOI](https://api.datacite.org/dois/10.6084/m9.figshare.20653440.v1) identifies [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) in `data.attributes.rightsList`. The [Figshare version endpoint](https://api.figshare.com/v2/articles/20653440/versions/1) identifies the file and has null licence fields in the December check. The explicit DOI registration and the original saved Figshare metadata agree on CC BY 4.0.

We retain six filtered relative abundance tables, a four-column quality index and a retrospective identifier list. We drop flagged and nonfinite entries, keep observed zeros, rename the six files and retain treatment and ASV membership for the study design. [Processing details](data/README.md#microbial-communities) describe the transformation. The measured data remain attributed to the source authors under CC BY 4.0. No Figshare program runs in this workflow.

## Stored energy

Operador Nacional do Sistema Elétrico (ONS), [EAR Diário por Subsistema](https://dados.ons.org.br/dataset/ear-diario-por-subsistema), Southeast/Centre-West subsystem, Brazil. The study uses data accessed on 12 October 2026. The [official catalogue entry](https://dados.ons.org.br/api/3/action/package_show?id=ear-diario-por-subsistema) identifies **Creative Commons Attribution** (`license_id=cc-by`) with [this licence link](https://www.opendefinition.org/licenses/cc-by). It does not specify a version. Retain credit to ONS and the catalogue link.

We archive the two-column study extract of dates and verified stored energy in percent of capacity under this attribution. We retain dates from 1 January 2000 through 12 October 2026 inclusive. We divide by 100 for proportion forecasts and use arithmetic means of complete months in the monthly experiment. ONS may revise data. The [vintage comparison](data/README.md#stored-energy) documents differences and preserves the original input.

## Historical reference for Ribeiro et al.

The historical check uses [the monthly EAR file](https://github.com/tatianefribeiro/ubxiiarma/blob/main/EAR_southeast_may01-2000_aug31-2019.csv) from the authors' [UBXII-ARMA repository](https://github.com/tatianefribeiro/ubxiiarma), associated with [Ribeiro et al. (2024)](https://doi.org/10.1007/s40314-023-02513-5). We could not establish a separate redistribution licence for that CSV. The workflow downloads and hashes it locally. Keep it out of version control and release archives. The versioned reference table excludes the observed responses. This repository's seasonal fitting code implements the models independently. Only the historical comparison requires that file.

## Simulations and study outputs

The five simulated laws use the study's own random generators and seeds. There is no third-party simulation dataset. Attribute the empirical inputs above when reusing forecasts, tables or graphics derived from them. The proposed software licence grants no additional rights over source data or publication materials.

## Scope and third-party materials

The proposed [MIT licence](LICENSE) covers the authors' software. The manuscript, supplement, figures as publication artwork and third-party data retain their respective terms. The Springer Nature class and bibliography style in paper/springer/ and archive/ keep the notices in those files, which place them under the LaTeX Project Public License.

The [alternate figure design](https://github.com/PieroRamalho/Smap-COAM-R6/tree/7c8e6fe2d860db10a536060b2c501cd74f9bf008/figure-redesign) uses derivatives of [Latin Modern](https://ctan.org/pkg/lm) by Bogusław Jackowski and Janusz M. Nowacki. The custom files are renamed TrueType conversions of the regular, bold and italic faces. They use the family name LMRomanTT. The conversion script, original [GUST Font License](figures/figure-redesign/fonts/GUST-FONT-LICENSE.TXT), [manifest](figures/figure-redesign/fonts/MANIFEST-Latin-Modern.TXT) and [attribution notes](figures/figure-redesign/fonts/README-Latin-Modern.TXT) accompany the fonts. The original distribution is available from [CTAN](https://mirrors.ctan.org/fonts/lm.zip). The [LaTeX Project Public License](https://www.latex-project.org/lppl/lppl-1-3c/) applies under the GUST terms.
