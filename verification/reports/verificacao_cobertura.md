# Verificação independente da cobertura dos intervalos centrais de 90%

18/12/2026 · Microbioma, sete réplicas de treino, horizontes de 1, 3 e 7 dias.

## Achado numérico

A primeira versão de *calibrate.py* comparava as observações com os dois quantis invertidos em precisão dupla. Para distribuições muito concentradas perto de 1, o quantil de 95% pode ser arredondado para 1. A distribuição beta e a mistura com massa apenas em zero atribuem probabilidade nula ao ponto 1. Seu quantil de 95% é estritamente menor que 1. Portanto um valor observado de 1 jamais pode estar coberto.

A comparação individual entre a inversão original e as probabilidades de cauda encontrou **45 falsos acertos** nas três estratégias sem penalização, todos em alvos medidos iguais a 1, em uma única série, WC_X_0004. Apenas 8 das 405 linhas de *cover_free.csv* mudaram. Na estratégia SELECT, que admite penalização, a comparação identificou mais **16 falsos acertos** na mesma série. Esses números contam pares de estratégia e alvo, com alvos em comum. As doze medianas entre séries permaneceram idênticas. O ajuste, a seleção por CRPS e os dados medidos foram preservados.

| Estratégia | h em dias | Cobertos originais | Cobertos corretos | Alvos na série WC_X_0004 |
|---|---:|---:|---:|---:|
| FREE | 1 | 187 | 181 | 213 |
| FREE | 3 | 206 | 199 | 234 |
| FREE | 7 | 193 | 190 | 230 |
| J | 1 | 185 | 179 | 213 |
| J | 3 | 202 | 195 | 234 |
| J | 7 | 195 | 191 | 230 |
| J_r | 1 | 179 | 179 | 213 |
| J_r | 3 | 207 | 200 | 234 |
| J_r | 7 | 194 | 189 | 230 |
| SELECT | 1 | 187 | 181 | 213 |
| SELECT | 3 | 210 | 203 | 234 |
| SELECT | 7 | 195 | 192 | 230 |

SHA-256 da tabela inicial — 2e5cad95413f7bace957b0704d79db058af9e983836a8f81263ee52451b204f2.

Tanto *calibrate.py* quanto *study.py* passaram a exigir também $y<1$ para declarar cobertura. A regra vale para as distribuições avaliadas aqui. Um modelo com átomo em 1 exigiria tratamento próprio. A coluna *upper* pode continuar exibindo 1 por arredondamento.

## Procedimento de conferência

Na raiz do projeto, executar `python -B arma_edm/entrega/codigo/check_calibration.py` em Python sem otimização. Ambiente utilizado — Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1 e pandas 3.0.6. A conferência é determinística e apenas lê os arquivos. O programa é independente de *calibrate.py* e dos módulos de estimação. Não reajusta os parâmetros armazenados.

1. A partir de *inputs.zip*, mantive medidas finitas com indicador de ausência N. Para cada réplica externa reconstruí a interseção das origens válidas dos dois mergulhos finalistas em *folds.csv*. Conferi dia, réplica e alvo medido com *test.csv* e *unpenalised.csv*.
2. Em cada dobra recuperei FREE pela comparação dos menores CRPS de validação das famílias B e Z com penalização nula, dando preferência a B no empate. Para SELECT, repeti o procedimento incluindo todas as penalizações e conferi os três parâmetros de cada previsão contra os da família vencedora. A escolha coincidiu com a registrada em todas as dobras. Para J e J_r usei, respectivamente, as leis Z_TS e ZM_TS armazenadas em *forecast.npz*.
3. Para a distribuição preditiva com massa $p$ em zero e componente beta de parâmetros $a=\mu\phi$ e $b=(1-\mu)\phi$, a inclusão no intervalo central fechado de 90% exige simultaneamente
   $$
   F(y)=p+(1-p)I_y(a,b)\geq 0{,}05,\qquad
   1-F(y^-)=
   \begin{cases}
   1 & y=0,\\
   (1-p)\,\overline I_y(a,b) & y>0
   \end{cases}
   \geq 0{,}05.
   $$
   Usei as funções beta incompletas regularizadas direta e complementar, sem inverter quantis. No zero, o intervalo inclui a observação sempre que $p\geq 0{,}05$, inclusive quando $p\geq 0{,}95$ e o intervalo se reduz a [0, 0]. Em 1 a probabilidade da cauda superior é zero. A distância mínima de qualquer cauda ao limiar de 0,05 foi de $1{,}87\times 10^{-6}$.
4. Somei acertos e alvos entre réplicas antes de calcular a cobertura de cada série. Conferi as chaves e os denominadores e comparei cada percentual com tolerância absoluta de $10^{-12}$ ponto percentual.
5. Para SELECT, conferi a coluna *cover* por origem no arquivo de cada dobra e no agregado *micro/test.csv*. Para a tabela *coverage.csv*, usei o 12º, o 23º e o 34º valores entre 45 percentuais ordenados para obter os quartis e a mediana. A experiência com três réplicas de treino não contém SELECT.

## Resultados pela distribuição acumulada

Foram 1.068 dobras elegíveis e 40.048 alvos, com 17.506 zeros e 44 valores iguais a 1. As quatro estratégias totalizaram 160.192 comparações. A mediana atribui o mesmo peso a cada uma das 45 séries. A cobertura agregada pondera as séries pelo número de alvos.

| Estratégia | h | Cobertos / alvos | Zeros cobertos / zeros | Mediana (%) | Agregada (%) |
|---|---:|---:|---:|---:|---:|
| FREE | 1 | 10.841 / 13.556 | 4.286 / 5.968 | 83,036 | 79,972 |
| FREE | 3 | 10.481 / 13.464 | 3.941 / 5.905 | 79,876 | 77,845 |
| FREE | 7 | 10.060 / 13.028 | 3.665 / 5.633 | 77,778 | 77,218 |
| J | 1 | 12.371 / 13.556 | 5.906 / 5.968 | 91,349 | 91,258 |
| J | 3 | 12.323 / 13.464 | 5.847 / 5.905 | 92,038 | 91,526 |
| J | 7 | 11.898 / 13.028 | 5.574 / 5.633 | 91,362 | 91,326 |
| J_r | 1 | 12.408 / 13.556 | 5.893 / 5.968 | 91,483 | 91,531 |
| J_r | 3 | 12.330 / 13.464 | 5.844 / 5.905 | 91,900 | 91,578 |
| J_r | 7 | 11.851 / 13.028 | 5.580 / 5.633 | 91,362 | 90,966 |
| SELECT | 1 | 10.981 / 13.556 | 4.407 / 5.968 | 83,444 | 81,005 |
| SELECT | 3 | 10.595 / 13.464 | 4.022 / 5.905 | 80,782 | 78,691 |
| SELECT | 7 | 10.100 / 13.028 | 3.691 / 5.633 | 77,778 | 77,525 |

Em SELECT, o terceiro quartil de um dia passou de 87,742% para 87,234%. Os demais quartis permaneceram idênticos. As medianas a um e três dias seguem abaixo de 85%, de modo que H5 continua sem atingir o critério registrado.

A massa em zero pode fazer a probabilidade preditiva de um intervalo central fechado superar 90%. A proximidade da cobertura observada ao nível nominal, por si só, não demonstra calibração condicional.

## Conferência final dos arquivos corrigidos

O programa terminou com sucesso. A diferença máxima em *cover_free.csv* foi zero. Todas as 40.048 classificações individuais de SELECT coincidiram nos arquivos de cada dobra e no agregado. Os percentuais de *coverage.csv* atenderam à tolerância definida. As assinaturas SHA-256 dos arquivos conferidos foram

| Arquivo | SHA-256 |
|---|---|
| tables/cover_free.csv | 4f1f7948a7b0c78c9eaae4c9322119e540562d0ebd4f6bb6c8950d9976a56e67 |
| tables/coverage.csv | 24e3f170acb2e90a815c0a902b7e296dd76c953ea104d60fd7d37cb160a1b781 |
| micro/test.csv | 4d8372d9f32faf86c88695f1a4d62916b630ac85893bbdd6236bf2ea5b589849 |
