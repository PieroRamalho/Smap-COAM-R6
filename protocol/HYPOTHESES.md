# Expectations and evaluation criteria

The first seven expectations were already present in §6.1 on page 20 of the authors' 48-page manuscript by 18 December 2026. The precise original date could not be verified. This table is a transcription in the current notation. The [18 December protocol](protocolo-v1.md) retained those expectations and added M.

| ID | A priori expectation |
|---|---|
| E1 | In G, the global fit needs no localisation. T, L and J should offer little difference or cost. |
| E2 | In T, L should improve on G even without dependence on the state. J should add nothing to T. |
| E3 | In S, J should beat T and T should not beat G. |
| E4 | In TS, T should beat G and J should beat T. |
| E5 | The penalty should matter most for the tightest neighbourhoods and libraries of three replicates. |
| E6 | The zero-inflated model should beat beta across the original four laws. |
| E7 | In G, the classical local S-map should beat its linear version despite linearity on the link scale. |
| M | The local AR should beat the global AR in the presence of omitted MA dynamics, then lose its advantage against the global ARMA. Retain both inequalities, including any failure. |

The supplement discusses the individual outcomes. In particular, E5 cannot be settled by comparing selected penalties alone. The simulations do not identify the data-generating mechanism of either empirical application.

## Microbial criteria recorded on 18 December

The exact thresholds and subgroups below are copied directly from the [initial register](protocolo-v1.md). The horizon of seven days is exploratory. SELECT is the original menu, distinct from FREE in the article. Shared communities preclude treating the target series as independent community replicates.

- H1a. ANCHOR beta vs TIMESTATE beta com sete réplicas tem mediana ≤ +0,5% em todos os horizontes. H1b. Com três, h=1, mediana ≤ −1% e p < 0,05. H1c. Maior ganho com três em mais da metade das séries a h=1.
- H2. ANCHOR ZIB vs ANCHOR beta a h=1. Mais de 30% de zeros medidos exige mediana ≤ −3% e p < 0,05. Nas demais a mediana deve estar entre −2% e +2%.
- H3. SELECT melhora contra cada um dos onze comparadores a 1 e 3 dias, mediana < 0 e p < 0,05 nas 45 séries, sem escolher só comparadores favoráveis.
- H4. TIMESTATE ZIB vs TIME ZIB a h=1 tem mediana ≤ −2%, melhora significativa em pelo menos um terço das séries, mediana negativa no conjunto C.
- H5. Mediana das coberturas de SELECT para o intervalo central de 90% entre 85% e 95% em h=1 e h=3.

The generated decisions appear in `entrega/codigo/tables/hypotheses.json`. With the fits of 18 December, without imputation, H1a, H3 and H4 were met and H1b, H1c, H2 and H5 were not. With the current fits, where missing delays are imputed, H2 is also met: the median change is −4.90% in the 31 series with more than 30% of zeros and −1.40% in the others. The other outcomes did not change. A tolerance criterion is not a test of equivalence.
