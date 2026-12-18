# Verificação independente da energia direta e da teoria sem penalização

18/12/2026. Comparei os arquivos de `codigo/energy_v2` com o calendário, os dados e os critérios originais por meio de [check_direct.py](../original/check_direct.py). O script não importa funções dos programas que produziram os ajustes. Executei `python -B codigo/check_direct.py` a partir de `arma_edm/entrega`, usando uma thread numérica, sem alterar os resultados da pesquisa. O processo terminou com código zero. Esta nota não é a revisão dos comparadores sazonais de Ribeiro, que preparei separadamente e que precisam de outro verificador.

## Conclusões

Não encontrei erro de data, alvo, escore, peso efetivo ou escolha entre os candidatos gravados. Na sensibilidade mensal, a diferença entre a recursão local e o modelo global na escolha sem localização está abaixo da variação numérica observada ao reotimizar. A localização fixa em θ=1 deve continuar exploratória. A correção não altera o significado do experimento.

| Horizonte | Treino | Validação | Reajuste | Teste | Primeiro e último alvo |
|---|---:|---:|---:|---:|---|
| Um mês | 172 | 36 | 208 | 93 | 31/01/2019 a 30/09/2026 |
| Sete dias | 936 | 52 | 988 | 405 | 14/01/2019 a 12/10/2026 |
| Trinta dias | 883 | 48 | 935 | 401 | 06/02/2019 a 07/10/2026 |
| Sessenta dias | 884 | 44 | 936 | 397 | 08/03/2019 a 09/10/2026 |

Os números são contagens de origens na interseção de atrasos finalistas. Não somar tamanhos de treino e de reajuste. A série é uma única trajetória e os erros de horizontes sobrepostos dependem entre si.

## O que foi recalculado

1. **Série e datas.** Conferi o SHA-256 do CSV diário e a continuidade das datas. Agrupei por mês civil, com soma compensada e exclusão de mês incompleto. A posição do índice mensal nos CSV de saída é o fim do mês. A versão preservada de `energy-v2.log` mostra o primeiro dia como índice de agrupamento na linha de diagnóstico. O painel gravado usa o fim do mês. As origens diárias são segundas-feiras, com estado e alvo separados por dias corridos. Em todos os casos o último alvo de treino ou reajuste já é conhecido na primeira emissão subsequente.
2. **Triagem.** Recalculei os 282 pares dimensão–atraso admissíveis, o CRPS numérico da Gaussiana censurada e a correlação do simplex. Usei mínimos quadrados na escala original e desempate lexicográfico por instante. Os dois finalistas por horizonte foram reproduzidos. Recalculei a seleção de θ do clássico, os multiplicadores das linhas e a regressão ponderada por decomposição em valores singulares. Refiz ainda o erro de persistência.
3. **Decisões e escores.** Para cada um dos 40 menus, filtrei os 110 registros de validação pelas restrições aplicáveis e recuperei o menor CRPS com desempate pelos hiperparâmetros. Oito menus por horizonte não admitem a penalização. Os outros dois são os controles históricos. O código de verificação integra a CDF ao quadrado e a sobrevivência ao quadrado com Gauss–Legendre, 64 nós por trecho, em intervalos separados pelo alvo, localização e regiões de cauda. Cobertura de 12.960 escores beta diretos, incluindo controles e escolhas repetidas, e 372 escores de recursão completa ou coluna congelada. Recalculei ainda a concentração dos pesos, a mediana e as substituições por suporte curto. Os indicadores gravados de otimização global são positivos nas configurações examinadas.
4. **Ajustes globais.** A matriz de coeficientes íntegra não está na exportação. Por isso reconstruí a transformação afim de cada um dos oito modelos globais a partir das médias previstas, da precisão e do coeficiente MA gravado. Para um vetor de regressores $x_t$ e $d$ fixo, a predição toma a forma $B_t b+C_t$ em escala logit, com $B_t=x_t-d B_{t-h}$ e $C_t=d(u_t-C_{t-h})$ depois de existir um predecessor. Antes disso, $B_t=x_t$ e $C_t=0$. O cálculo avança dia a dia, inclusive fora das emissões semanais. Recuperar $b$ por mínimos quadrados confere a compatibilidade das previsões com uma única recursão. A derivada em $d$ usa a recorrência $r_t-d\,\partial_d\eta_t$. Calculei o escore no treino de reajuste, incluindo o pequeno termo quadrático numérico. O maior componente absoluto por linha foi inferior a 0,00047. É um diagnóstico de estacionariedade aproximada após reconstrução dos parâmetros. Não é uma nova previsão obtida sem observar os resultados gravados, nem certifica o ótimo global.
5. **Recursões mensais.** Reestimei as duas especificações em todas as 93 origens para os dois valores de θ. Usei um sistema bidiagonal inferior para os preditores e suas derivadas. No ramo congelado, usei os resíduos globais reconstruídos. Recalculei o histórico até a emissão em laço escalar no ramo recursivo. Os limites e o ponto de partida são os do exercício original, mas o cálculo do gradiente e a tolerância do L-BFGS-B diferem. A tolerância relativa foi reduzida de 1e−10 para 1e−12. A cota do erro de congelamento valeu tanto nos registros quanto nas novas soluções. Na análise em θ=1, reproduzi a variante A com trigama da biblioteca SciPy e matriz completa de informação em quatro passos de Fisher, mantendo o mesmo critério de parada conjunta.

## Interpretação das diferenças

No ajuste selecionado em validação, θ=0 e nenhuma ponderação temporal, a regra A chama diretamente o ajuste global recursivo. O controle “frozen” otimiza de novo a regressão com resíduos congelados. Essa distinção explica por que o segundo procedimento pode mudar mesmo sob pesos uniformes. A diferença de aproximadamente 1,7e−9 entre os CRPS médios originais de D e A nesse caso é menor que a sensibilidade à tolerância. Não a interpretar como vantagem de D. No diagnóstico posterior com θ=1, o CRPS médio de D continuou ligeiramente inferior ao da regressão congelada reotimizada. Esse resultado não autoriza reescolher θ pelo teste.

A maior diferença individual de CRPS após reotimização foi 1,45e−5 em valor absoluto, arredondada para cima. Ela mede o efeito de reestimar, distinto da diferença máxima de 2,8e−13 entre os escores das mesmas distribuições. O teste do S-map clássico compara métodos numéricos de mínimos quadrados diferentes e admite erro de até 3e−7. A diferença observada foi inferior a 6,4e−9. Os limites dos testes do script são tolerâncias computacionais, sem significado inferencial.

## Escopo restante

O verificador não reestimou cada regressão local diária, nem repetiu o perfil aproximado e a busca contínua completa de cada candidato de validação. A recuperação da decisão é condicional aos candidatos de validação gravados. Também não houve prova de que o conjunto avaliado contém o ótimo de uma busca contínua irrestrita. Os 12.960 escores incluem previsões idênticas selecionadas por menus distintos. A amostra tem 1.296 origens, não 12.960 observações independentes.

## Saída da execução

```text
monthly recursive.csv means A, frozen, D 0.01581208575240826 0.015825936580874958 0.01581208406614352 independent frozen, D 0.01582580274791701 0.015812014909163084
monthly recursive_fixed.csv means A, frozen, D 0.014863263458822929 0.01486314711359785 0.014821116789619702 independent frozen, D 0.01486325035236465 0.01482108515604627
1 rows [172, 36, 208, 93] screen 51 validation 27 test dates 2019-01-31 2026-09-30
7 rows [936, 52, 988, 405] screen 77 validation 31 test dates 2019-01-14 2026-10-12
30 rows [883, 48, 935, 401] screen 77 validation 26 test dates 2019-02-06 2026-10-07
60 rows [884, 44, 936, 397] screen 77 validation 26 test dates 2019-03-08 2026-10-09
screens 282 val candidates 110 chosen 40 origins 1296 beta scores 12960 recursive+frozen scores 372
Kish 6.821210263e-13
affine_mu 2.498001805e-15
beta_quad 2.797196069e-13
chosen 0
classical 6.316489715e-09
fisher_A 2.147587663e-14
fisher_iterations 4
global_gradient_per_row 0.0004690042231
global_phi 0
linear 1.783713397e-09
median_m 2.273736754e-13
observations 1.110223025e-16
persistence 2.220446049e-16
recursive_A 0
recursive_error 1.186699752e-05
recursive_y 0
refit_crps 1.444041905e-05
refit_d 0.001535688684
refit_logphi 8.587141163e-05
refit_mu 2.011037498e-05
refits 372
screen_crps 1.493249968e-14
simplex_rho 7.771561172e-16
```

## Nova leitura das demonstrações após a retirada da âncora

A [verificação matemática anterior](verificacao_teoria.md) refere-se aos textos antes da movimentação editorial. Recomparei a íntegra de [theory.tex](../../paper/artigo/theory.tex), [control.tex](../../paper/suplemento/control.tex) e [proofs.tex](../../paper/suplemento/proofs.tex) após a alteração. As assinaturas desta nota identificam essa revisão posterior. A hipótese de admissibilidade do ótimo irrestrito na proposição de risco permanece no suplemento.

- No texto principal o critério é $L$, o diferencial do primeiro estágio reduz-se a $A\,\mathrm d\hat v=\partial_\zeta\nabla_v L[\mathrm d\zeta]$ e a identidade para a derivada em θ segue do caso sem penalização com $A=-\nabla_v^2 L$. O termo comum a todas as derivadas dos pesos cancela pela equação de estacionariedade. A derivada vale no ramo congelado. A convenção que troca para o ajuste recursivo no canto uniforme pode produzir descontinuidade. O texto revisto explicita a distinção.
- O controle suplementar recupera o caso principal em λ=0 para a mesma recursão, com as ressalvas sobre parâmetros interiores e suporte. A ordem de perturbação conserva a hipótese de largura decrescente. As identidades da média ponderada, do risco compartilhado e do teste de Newton permanecem condicionais às suas hipóteses.
- As provas do limite de Kish e do cruzamento mantêm o argumento conferido na leitura anterior. A observação nova para $a(0)=1$ é correta porque $H_s(d_s)=Kcs+o(s)$, da ordem regular. Não a extrapolar para o critério de recuperação, que exige $a(0)>1$ e $C_0\ne0$.
- Os rótulos TeX repetidos entre o artigo e o suplemento pertencem a documentos compilados separadamente. A conferência não detectou contradição entre o estimador não penalizado do artigo e a generalização do suplemento.

## Assinaturas SHA-256

| Arquivo | SHA-256 |
|---|---|
| `artigo/theory.tex` | `AD1E8B1AEC75D7DB3CB835C4FA54839AB6714F3A4FDCA8DF6B707E56367D6E09` |
| `suplemento/control.tex` | `BE4845D789490CF0FF71C7FC8903212C565F11B08DCFEBE272ECB94C1472FE26` |
| `suplemento/proofs.tex` | `C902B7852016C2B31F400298C3726A9DE1A61982C97F9FA7535E993AB6572345` |
| `codigo/check_direct.py` | `430675C0D6EA4E397E28B42C27FFAC99F04DFE70CC8CF624470949AEB01EDEB3` |
| `codigo/energy.py` | `90C8850292B9F94D57B843793F38AE3255665C8C296548B388B8971C461913DE` |
| `codigo/recursive.py` | `E005D7D89F8C14265F246E1D10D67EE8E333964BFF76ECD58C97E3C8342E7191` |
| `codigo/energy_v2/test.csv` | `1947C85D73D2728971AF9EC11DEE493E9EB5893935EB96044ECDFC741E5E5CC3` |
| `codigo/energy_v2/choices.csv` | `FE9508C5F4BA460197429BC154F522DA22B0E8D2175FD44338306EF0D4343FED` |
| `codigo/energy_v2/monthly_1/recursive.csv` | `BC8420BD11B859C235E8601F853120F3C34E12D74EBBA70D0803B0D4CD639A1C` |
| `codigo/energy_v2/monthly_1/recursive_fixed.csv` | `89336E15D7DCB3AAC004D974CFB5CC1A4582F0A22E18D1730F9355237F0954B7` |

