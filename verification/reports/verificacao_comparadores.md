# Conferência independente dos comparadores medidos

Um agente diferente do responsável por `bench.py` e `scores.py` examinou esses programas e as rotinas de cLV, GP, verossimilhança e regressão ponderada em 18/12/2026. O programa `codigo/check_comparadores.py` não importa esses módulos. Usa as medições, os indicadores originais de qualidade, a identificação das séries, os pares de atrasos de `folds.csv` e os arquivos finais em `comparadores/results/folds/`. As pastas de cronometragem não participaram.

## Procedimento e resultado observado

Executamos `python -B arma_edm/entrega/codigo/check_comparadores.py --horizons 1` na raiz do projeto. A amostra foi formada pelas dobras de índices 0 e 3 da primeira série elegível em ordem alfabética de cada um dos seis tratamentos. A amostra de um dia compreendeu SA_X_0002, SB_X_0001, SC_X_0001, WA_X_0002, WB_X_0001 e WC_X_0003. Foram 12 dobras, 395 origens de teste e 516 de validação. O registro é amostral e foi feito com a rodada mais longa ainda em curso.

- Os hashes de `bench.py`, `scores.py`, `inputs.zip` e `series_info.csv` bateram com os de `results/versions.json`.
- Reconstruímos as quatro partições a partir de réplica, dia, horizonte e coordenadas de ambos os finalistas. Cada valor precisou ser finito com `missing=N`. A assinatura de todos os índices coincidiu com a gravada no arquivo de cada dobra. Não houve divergência de dia, réplica ou valor observado. Os alvos ao avaliar permaneceram na escala original.
- Recalculamos os mínimos registrados de θ, de penalidade ridge do cLV e de escala de GP, GP com dia e boosting. As 60 escolhas coincidiram. O primeiro par de atrasos da triagem é compartilhado pelos comparadores, sem seleção particular de E por cada concorrente. Esta auditoria usa os dois finalistas gravados e não verifica a ordenação da triagem anterior.
- Reajustamos LN-AR por mínimos quadrados com intercepto nos logitos dos atrasos sem padronização, com estimativa de desvio residual corrigida pelos graus de liberdade. A maior diferença de preditor foi de 5,62 × 10⁻¹⁴. Para calcular o CRPS, integramos na escala observada o quadrado da diferença entre a função de distribuição e o indicador do alvo. O motor original integra a perda quantílica na escala normal. O controle incluiu 395 casos de LN-AR, 198 de GP, 198 de GP com dia e 112 de boosting na escala logit. As demais previsões gaussianas foram conferidas por integral da lei censurada.
- Recriamos o cLV a partir de dias consecutivos medidos na mesma réplica, com as seis referências na validação e as sete no teste. Os componentes, o denominador e a quantidade de transições coincidiram em cada etapa. O ajuste independente usou um desenho aumentado para ridge, resolvido por decomposição QR com pivoteamento. Foram usados os mesmos fluxos aleatórios registrados. O maior desvio entre os 158.000 valores simulados de teste foi de 6,61 × 10⁻¹⁵. Na validação, os 2.064 escores das quatro penalidades foram reproduzidos com erro inferior a 10⁻¹⁵. O teste recalculou a estatística U mediante distâncias explícitas de todos os pares distintos entre os 400 sorteios, sem a fórmula baseada na ordenação.

| Modelo | Verificação por origem | Maior desvio absoluto de CRPS no teste |
|---|---|---:|
| Persistência | Distribuição empírica dos incrementos no logito | 1,81 × 10⁻¹⁶ |
| Climatologia | Distribuição empírica no entorno do dia, estendendo em caso de ausência | 2,78 × 10⁻¹⁶ |
| βAR | Funções beta complementares e duplicação gama | 1,47 × 10⁻¹⁵ |
| LN-AR | Integração adaptativa da CDF | 1,12 × 10⁻¹⁵ |
| ZIB-AR | Mistura com o átomo e fórmula alternativa da beta | 2,73 × 10⁻¹⁵ |
| S-map clássico | Integração adaptativa da CDF censurada | 1,12 × 10⁻¹⁶ |
| S-map linear | Integração adaptativa da CDF censurada | 1,12 × 10⁻¹⁶ |
| GP-EDM | Integração adaptativa da CDF | 1,23 × 10⁻¹⁵ |
| GP-EDM com dia | Integração adaptativa da CDF | 1,12 × 10⁻¹⁵ |
| cLV | Distâncias entre pares, diagonal excluída | 1,12 × 10⁻¹⁶ |
| Boosting | Integração adaptativa da CDF | 4,45 × 10⁻¹⁶ |

Limites superiores arredondados para cima. As 395 origens são as mesmas nas onze linhas. Os valores completos saem do verificador.

## Interpretação e limites

Na aplicação microbiana o S-map clássico admite θ zero, pondera no espaço das observações e corrige a variância por tamanho efetivo. Na simulação a versão localizada de E7 exige θ estritamente positivo e usa a variância de máxima verossimilhança. Essas diferenças devem permanecer explícitas.

O cLV utiliza as composições medidas, a lista retrospectiva de alvos e todas as transições diárias válidas das réplicas de referência. Ele não tem as mesmas linhas internas de ajuste dos modelos diretos de horizonte h. É a lista de consultas e alvos de teste que deve coincidir. A pseudo-observação composicional de 0,001 para razões logarítmicas não interpola dias ausentes. A seleção da penalidade por Monte Carlo tem ruído mesmo com fluxos comuns entre candidatos.

Para GP, boosting, BAR, ZIBAR e os S-maps microbianos recalculamos os escores a partir das distribuições arquivadas. Não executamos nova otimização de todos esses métodos. O código de GP usa até 400 linhas para calibrar hiperparâmetros e a biblioteca inteira na predição. Não há certificado geral de máximo. Este parecer não demonstra os resultados de H1–H5 nem pode ser estendido sem checagem às demais dobras ou aos demais horizontes. Após o fechamento da rodada, o comando com `--horizons 1 3 7` amplia o mesmo teste para os três horizontes.

