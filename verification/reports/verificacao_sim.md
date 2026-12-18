# Verificação independente da simulação

Em 18/12/2026, um agente distinto do autor do motor leu os protocolos, o código original e os novos programas. Executou `python -B arma_edm/entrega/codigo/check_simulation.py` na pasta do projeto, sem importar os módulos de previsão. A checagem abaixo é amostral. A execução completa ainda estava em curso.

## O que foi refeito

A regra de amostragem usa os painéis de índices 0 e 1 de cada lei. Para G, T, S e TS entram as duas bibliotecas, com 7 e 3 réplicas. M tem somente 7. São 18 combinações de painel e tamanho de biblioteca, com 54 previsões cada. Os dois tamanhos usam os mesmos alvos. Portanto 972 registros de teste correspondem a 540 alvos distintos.

O verificador regenera as oito trajetórias por painel, com sorteios na mesma sequência, e calcula as probabilidades, médias e resíduos condicionais. Reconstrói o S-map clássico por mínimos quadrados ponderados, com uma decomposição direta do desenho em lugar da inversão das equações normais. A avaliação da normal censurada usa quadratura da função de distribuição. O oráculo foi conferido de duas maneiras, por integração adaptativa da diferença quadrática de funções de distribuição e por uma expressão alternativa com a identidade de duplicação da função gama.

| Checagem | Valores comparados | Maior erro absoluto |
|---|---:|---:|
| Alvo, massa no zero, média positiva e resíduo do gerador | 972 de cada | 0 |
| Equação da média em M, a partir da terceira observação | 1.728 | 1,78 × 10⁻¹⁵ |
| Inovação disponível na emissão em M | 1.744 | 4,45 × 10⁻¹⁶ |
| CRPS do oráculo pela integral na escala original | 972 | 4,14 × 10⁻¹⁵ |
| CRPS do oráculo por duplicação gama | 972 | 3,35 × 10⁻¹⁵ |
| CRPS das previsões beta e ZIB armazenadas, incluindo SELECT quando disponível | 12.744 | 5,68 × 10⁻¹⁵ |
| CRPS do S-map clássico e do linear | 972 de cada | 3,51 × 10⁻¹⁴ e 7,08 × 10⁻¹⁵ |
| Mínimo de validação entre os finalistas registrados | 220 | 0 |
| Parâmetros de cada escolha e mediana de Kish das previsões | 1.100 e 236 | 0 |

Os erros acima foram arredondados para cima. Os quantitativos e valores sem arredondamento saem no terminal ao executar o verificador. Os 220 mínimos entre finalistas respeitaram as restrições de GLOBAL, TIME, LOCAL, TS e ANCHOR. A escolha entre as duas famílias sem MA para SELECT coincidiu em toda a amostra. O S-map clássico de E7 usa apenas valores estritamente positivos de θ para comparação com o linear. A escolha desse θ foi refeita na segunda réplica, com as referências indicadas nos protocolos. Os ajustes globais selecionados na amostra não tinham sinalização de falha de otimização.

## Diferenças frente ao desenho antigo

Comparamos as funções `nivel`, `cond`, `gera_painel` e `roda_painel` de `sim_metodo.py` com `simulation.py`, `design.py`, `study.py` e `engine.py`. O SHA-256 da fonte externa foi 42bb99534d93fb9514554188d3ec1d4cd4de5156a76a803af1a5320dd72c7093. O verificador não depende da presença desse arquivo, mas confere o hash se ele estiver disponível.

- A média condicional mantém a estrutura das quatro leis G, T, S e TS e os coeficientes antigos. Para S, o centro de transição é −2. Na lei TS o centro se desloca com o calendário. O aquecimento é de 30 passos com o calendário fixado em zero. A semente mudou conforme o registro. No processo M não há átomo e o coeficiente do resíduo é 0,55.
- O recorte usado como entrada do logito também mudou no gerador, de 0,001 para 0,00001. Isso altera as leis efetivas de transição depois de um zero. As frequências antigas de zeros e resultados históricos não se transferem à nova simulação.
- No programa antigo, índices de emissão pares contados de zero também filtravam a biblioteca. O desenho novo usa todos os dias elegíveis das réplicas de referência. As consultas são emitidas nos dias 2, 4, …, 108 contados de um, com alvo um dia depois. A unidade experimental é o painel, sem independência presumida entre origens ou tamanhos de biblioteca.
- A variância gaussiana do comparador clássico na nova simulação usa a média dos resíduos quadráticos ponderados. O programa original empregava correção por graus de liberdade. A versão atual dos comparadores microbianos mantém a correção. As tabelas devem distinguir esses protocolos.
- A avaliação agora usa CRPS integral. O conjunto de finalistas é precedido por um perfil de uma iteração de Fisher. Em LOCAL e TS o ponto global sem MA ou com MA, conforme a família, pode também ser selecionado. A comparação adicional com MA só existe com sete referências. No teste de dinâmica MA em M compare B_GLOBAL, B_LOCAL, BM_GLOBAL e BM_LOCAL diretamente, sem atribuir ao estado uma diferença de menus.
- O campo `resid` guarda o erro prévio do gerador, inclusive nas leis que não o utilizam. Aparece entre os diagnósticos gravados e não entra nos regressores estimados a partir do teste. O modelo ajustado tem seu próprio filtro causal.

## Limites

Este controle não ajustou de novo as regressões beta locais nem certificou convergência dos algoritmos. Não reproduziu todos os perfis de triagem, as 32 sementes por lei, a integração posterior de riscos esperados ou a análise consolidada de E1–E7. As verificações de seleção dizem respeito aos candidatos efetivamente registrados. O conjunto de observações conferidas foi definido pelos menores índices de painel, sem escolha pelo desempenho.

| Arquivo no momento da leitura | SHA-256 |
|---|---|
| simulation.py | f2428b3db8106ade2ae3524d19b835d206e560819d45d66cdb488289949e2607 |
| study.py | af72596a161efeb67bc38fd0ca8cb3160581dd54513493a92f44c251ce8906bb |
| engine.py | 1e140f9d2f547c8b2fc453730e03b854ff97ac3382fb354f2b763d5315396747 |
| design.py | 69ec260fab5d2e8972efb25c51fc91227ab1eac01eee20e31e99a671234b5999 |

