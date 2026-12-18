# Auditoria independente da retirada da penalização local

Em 18/12/2026, um agente diferente do responsável por `study.py` e `removal.py` conferiu a seleção e a tabela do microbioma medido, com sete réplicas de referência. Executou `python -B arma_edm/entrega/codigo/check_retirada.py --stress` na raiz do projeto.

**Conclusão.** É possível retirar a opção de penalização positiva sem alterar os finalistas de penalidade zero na versão examinada. Para escolher entre beta e ZIB sem MA em cada dobra, basta aplicar o mínimo de validação entre B_TS e Z_TS, com empate resolvido a favor de B_TS. Esse procedimento é chamado FREE. As previsões selecionadas podem mudar em relação ao menu com penalização, chamado SELECT. Os resultados calculados para SELECT não devem ser reatribuídos a FREE.

## Por que a seleção permanece válida

1. O rastreio de E e τ em `design.py` usa a biblioteca de treino e a réplica de validação. O teste só define se existe uma previsão avaliável depois da escolha. Uma dobra sem teste não contribui para os resultados.
2. Em `study.profiles` a etapa de Fisher parte do mesmo ajuste global, calculado uma vez. O perfil com λ igual a 25 é avaliado em separado. Em `engine.step`, a estabilização da matriz é aplicada a uma soma nova. Não altera a matriz de informação do perfil vizinho. Em `Fit.predict`, os parâmetros são copiados do global a cada consulta ao menu. Não há continuação entre valores de λ.
3. Em `study.choose`, as restrições TIME, LOCAL e TS só admitem λ zero. O candidato positivo entra em ANCHOR. O intervalo do refinamento de θ é definido por `best('TS')` e os pontos adicionais usam λ zero. Os desempates dentro de uma família empregam a ordem de CRPS, E, τ, θ, H e λ. A filtragem dos candidatos positivos não retira nenhum ponto usado na busca dos demais.
4. Embora `removal.py` leia a tabela de teste antes de selecionar, a escolha entre famílias usa unicamente a coluna `val` de `choices.csv`. Para conferir a separação, a rotina independente calculou primeiro todo o plano de escolhas a partir dos arquivos `validation.csv`, sem ler `choices.csv`, `test.csv`, os indicadores de convergência ou o suporte de teste. Só depois comparou os parâmetros e os escores das previsões selecionadas.
5. O ramo de teste não é usado para escolher θ, H, família ou penalização na dobra. No desenho de transferência, a série de teste fornece o próprio estado de consulta e, no caso com MA, sua história medida até a emissão. A lista retrospectiva de séries e a decisão editorial de examinar a retirada após conhecer resultados ainda limitam a interpretação confirmatória.

## Conferência quantitativa

Foram examinados 1.068 arquivos de validação, 48.212 finalistas com λ zero e 6.378 com λ igual a 25. As 17.088 escolhas de modelo das dobras com sete referências coincidiram com a reconstrução. Houve três empates de validação entre famílias para FREE e três para SELECT. O verificador confirmou a correspondência de família e escore em cada uma das 40.048 linhas de `unpenalised.csv`. Recalculou os quatro contrastes nos três horizontes e nos três estratos de `tables/removal.csv`. As 36 linhas coincidiram em todas as contagens e nos valores de p. A maior discrepância dos percentuais foi inferior a 4,45 × 10⁻¹⁴ ponto percentual, associada à ordem de soma.

| Horizonte em dias | Origens | Dobras | SELECT usou λ positivo | CRPS diferentes | Mediana por série (%) | Ganhos, empates, perdas de SELECT | Diferença agregada (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 13.556 | 354 | 49 | 1.920 | 0 | 18, 15, 12 | −0,22208 |
| 3 | 13.464 | 354 | 53 | 1.997 | 0 | 16, 13, 16 | +0,13739 |
| 7 | 13.028 | 360 | 55 | 1.862 | 0 | 14, 16, 15 | −0,00005 |

A direção é SELECT em relação a FREE, com sinal negativo favorável a SELECT. A tabela resume as linhas `all` deste contraste verificadas pelo script. Uma mediana nula não demonstra equivalência. Na família ZIB com regressor de erro, o contraste ZM_ANCHOR em relação a ZM_TS a três dias tem mediana positiva de cerca de 0,074% e 12 ganhos, seis empates e 27 perdas. Atribuir mediana zero a todas as comparações seria incorreto.

## Teste de remoção física e ocultação da trajetória

A opção `--stress` repete uma parte do cálculo usando apenas o núcleo de verossimilhança de `engine.py`, a rotina de rastreio de `design.py` e uma nova implementação da busca. Não importa `study.py`, `evaluate.py` nem `removal.py`. Substitui por ausências todas as medições da réplica de teste da primeira série e dobra elegíveis em ordem alfabética, SA_X_0002, dobra 0, em cada um dos três horizontes. A biblioteca de validação permanece completa quanto às referências permitidas. Repete a seleção dos atrasos, calcula o perfil ponto por ponto exclusivamente em λ zero e refina θ na configuração escolhida. Não há chamada de ajuste com λ positivo.

Os mesmos pares de atrasos e os mesmos 139 finalistas sem penalização foram recuperados nos nove casos de família e horizonte, com diferença máxima de CRPS de validação igual a zero. Este teste utiliza o mesmo núcleo numérico para isolar o efeito da remoção. Não é uma verificação independente de todas as derivadas do ajustador. O restante da auditoria verifica os registros de todas as dobras sem reotimizar cada regressão.

## Limites para o manuscrito

- A retirada refere-se ao termo quadrático local que encolhe coeficientes em direção ao ajuste global. A inicialização global, a substituição do bloco beta quando faltam vizinhos efetivos, a estimação global do resíduo, os limites numéricos, a pequena regularização dos ajustes globais e a estabilização diagonal dos passos de Fisher permanecem. Remover também esses mecanismos constituiria outro experimento.
- FREE escolhe entre duas famílias sem MA. Para comparar o efeito incremental da memória, os pares apropriados incluem ZM_TS e Z_TS ou ZM_LOCAL e Z_LOCAL. A seleção original de SELECT, sua cobertura, seu PIT e as hipóteses antigas devem ser identificados separadamente. Uma nova cobertura para FREE requer os quantis da família efetivamente escolhida em cada dobra.
- O estrato `low` usa a mediana do tamanho de Kish nas consultas de teste do vencedor sem penalização, dividida por E+2, ou por E+3 para ZM_TS. O limiar é o primeiro quartil por horizonte e contraste. Essa estratificação é descritiva, posterior à seleção. Ela não define hiperparâmetros. O estrato E≥5 de FREE tem duas, três e uma dobras nos três horizontes, insuficientes para uma generalização.
- A coluna `changed` conta diferenças exatas de CRPS por origem. Escores iguais não garantem distribuições idênticas. A coluna `tail` compara separadamente a média dos maiores 10% de perdas de cada procedimento, com arredondamento para cima. Os conjuntos de origens extremas podem diferir. Os testes por série são nominais e as bibliotecas se sobrepõem.
- O arquivo opcional `free_comparisons.csv` ainda não existia na execução registrada. Quando estiver presente, a mesma rotina também confere os contrastes contra os onze comparadores e as duas opções ZIB.

## Versões conferidas

| Arquivo | SHA-256 |
|---|---|
| study.py | d5e2c12c4bc632f2592f56500cc6ccb7d9b61ba1c39a829fd1dcf01450968557 |
| engine.py | 768a7a2fca9cbaa15edcd09a1d22894f43e120ca6284a2cd469efd5872d27672 |
| removal.py | 87e84581245944e84e59635872152cf98bf61e6910b393d5ad8b0d7dd6a45286 |
| tables/removal.csv | 3dd9c120427cec2ce1357550a4c0ef64c9ed8e599648877780b4ba038569dc25 |
| check_retirada.py | f6011222926620799ee2a4bbf03369753e3afed65a8f705e6ba1ec5a958a4ac4 |

