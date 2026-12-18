# Verificação independente do motor local e do desenho das dobras

Este registro interno foi produzido pelo agente encarregado dos comparadores, distinto de quem escreveu `design.py`, `engine.py` e `study.py`. Não constitui revisão externa. Os comparadores em `bench.py` foram desenvolvidos por este verificador e exigem uma segunda leitura por outra pessoa ou agente.

## Origens e seleção

A leitura independente combinou as tabelas brutas por réplica e dia, manteve a marca de qualidade N e a presença de valor finito e conferiu 35,869 observações das 45 séries. O teste independente construiu janelas de defasagens sem interpolação, atravessando apenas dias do mesmo painel. A seleção histórica de quais séries examinar permanece retrospectiva.

As contagens das 1,800 dobras e a identidade das 1,122,442 linhas do manifesto nas 1,068 dobras utilizáveis com sete réplicas foram reproduzidas. Os testes da biblioteca de sete réplicas incluem 13,556, 13,464 e 13,028 origens para um, três e sete dias, respectivamente.

Foram recalculados 13,156 ajustes da triagem por SVD com outro resolvedor e projeções simplex com desempate lexicográfico. A maior diferença absoluta no CRPS de triagem foi 1.94e-16, e na correlação simplex foi 3.89e-15. A lista ordenada de finalistas mudou em 0 dobras. Os candidatos da triagem são avaliados nas origens admissíveis de cada configuração, sob o limiar de retenção. A interseção comum é exigida na comparação dos finalistas.

## Recursão e derivadas

Em 20 casos sintéticos, um laço em tempo de calendário datou as inovações pelo respectivo alvo observado. Para horizonte h, a emissão t recebe o resíduo da previsão emitida em t−h, em cadeias intercaladas. As verificações incluíram zeros, lacunas, reinício por réplica e horizontes de um, três e sete dias. A alteração de valores posteriores à emissão verificada produziu variação máxima 0 no resíduo usado nessa emissão. Isso testa o filtro com origens fixas, sem garantir a ausência de todos os possíveis vazamentos em um estudo retrospectivo.

| Quantidade | Maior diferença |
|---|---:|
| Resíduo recursivo absoluto | 7.11e-15 |
| Gradiente adjunto escalonado | 1.06e-09 |
| Objetivo global contra densidades beta | 1.14e-13 |
| Gradiente da verossimilhança global com MA, escalonado | 1.56e-10 |
| Gradiente beta condicional local, escalonado | 5.67e-09 |
| Informação contra a transformação da matriz na parametrização de formas | 3.07e-12 |
| Informação em grade ampla de precisões, escalonada | 4.97e-09 |
| CRPS ZIB contra quadratura da função de distribuição | 5.22e-15 |
| CRPS gaussiano censurado contra quadratura | 2.22e-16 |

O erro escalonado divide a diferença absoluta por um mais o módulo da referência. Gradientes foram comparados por diferenças centrais de quarta ordem em pontos interiores. A verificação condicional não inclui a incerteza de estimação dos parâmetros globais. A informação é verificada no interior e como aproximação numérica para os argumentos recortados. Os testes não demonstram convergência do algoritmo, otimalidade global, validade de testes entre séries dependentes ou consistência estatística.

## Conferência das previsões salvas

Em 1,781 dobras de transferência e 288 células de simulação, o verificador conferiu 24,429 decisões de validação entre os candidatos efetivamente avaliados. A identidade da escolha foi recalculada por mínimo sob cada restrição, incluindo o desempate. Todas as observações do teste microbiano foram confrontadas com os dados medidos.

A checagem do CRPS usou a identidade de duplicação dos fatores gama em 979,797 perdas salvas, incluindo seleções coincidentes. A diferença máxima foi 1.73e-12 nos candidatos e 4.6e-15 no oráculo de simulação. Os limites centrais da estratégia SELECT apresentaram diferença máxima 0, com os indicadores de cobertura conferidos. A diferença máxima nos PIT positivos foi 0. Nos zeros foi verificado o pertencimento ao intervalo de aleatorização. Esta etapa usa os ajustes e candidatos arquivados, sem reotimizar todas as verossimilhanças.

## Reavaliação independente das hipóteses

O código `audit_hyp.py` verificou a correspondência de observação, dia, réplica, horizonte e dobra entre o estudo e os onze comparadores. Recalculou por série as variações relativas, o teste de postos de Wilcoxon bilateral e as contagens de melhora com Diebold–Mariano e correção HLN. A variância usa as distâncias em dias no interior de cada réplica, sem juntar pares através de lacunas. A coluna signed_permutation constitui uma sensibilidade com distribuição condicional exata dos postos médios e exclusão de zeros. O critério histórico usa o Wilcoxon padrão de SciPy.

A comparação automática com as tabelas de `evaluate.py` confirmou os totais e as decisões em 30 contrastes. As diferenças máximas foram 2.13e-14 ponto percentual nas medianas e 0 nos valores de p. Atenderam aos critérios H1a, H3, H4. Ficaram aquém dos critérios H1b, H1c, H2, H5. A oferta da penalidade teve ganho maior com três réplicas em 14 das séries. As medianas das coberturas a um e três dias foram 83.444% e 80.782%. A interpretação dos testes é nominal diante do compartilhamento de réplicas e da seleção retrospectiva das séries.

## Reproduzir

Execute no diretório dos comparadores, com as saídas de todo o estudo disponíveis.

    python -B audit_engine.py
    python -B audit_selection.py
    python -B audit_saved.py
    python -B audit_hyp.py
    python -B compare_reports.py
    python -B audit_report.py

As assinaturas SHA-256 das entradas verificadas e os desvios máximos ficam em `audit_engine.json` e `audit_selection.json`. A checagem de resultados salvos só gera `audit_saved.json` após a presença de todas as dobras. Os números acima usam vírgula como separador de milhares e ponto como separador decimal.
