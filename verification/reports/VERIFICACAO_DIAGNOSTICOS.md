# Verificação independente dos diagnósticos adicionais

18/12/2026. Um agente diferente do autor de [diagnosticos.py](../../exports/diagnosticos.py) refez os cálculos em [audit_diagnostics.py](../../exports/energia/audit_diagnostics.py). O verificador usa apenas os arquivos de entrada e resultados, sem importar os módulos que produziram os ajustes e diagnósticos. Ele também assina o estudo de janelas anuais da energia diária. Portanto esta nota **não** constitui uma auditoria independente daquele estudo diário.

Comando no diretório desta nota, sem escrever nas entradas, usando Python no Windows.

    python -B audit_diagnostics.py

A [saída completa](audit_diagnostics.txt) registra as assinaturas SHA-256 dos arquivos lidos e resultados em precisão ampliada. A execução terminou sem divergências acima das tolerâncias. O código principal permaneceu intacto.

## Reamostragem do microbioma

- Para as 40.048 origens das 1.068 dobras com sete réplicas de biblioteca, o verificador reconstituiu pela perda de validação o seletor FREE entre B_TS e Z_TS. Conferiu os alvos, dias, horizontes, réplicas, chave de dobra e a correspondência com os concorrentes. Todas as perdas e famílias de FREE coincidiram com a versão armazenada.
- A unidade de reamostragem é a réplica de teste inteira, dentro de cada um de seis tratamentos fixos. Em cada tratamento foram sorteadas oito réplicas com reposição. Uma única multiplicidade por réplica foi aplicada a todas as séries, dias, horizontes e estratégias daquele tratamento. O código independente gera os blocos por tratamento, em sequência, com o mesmo gerador multinomial de semente 18122027. Ele calcula separadamente o número de origens e as médias ponderadas de CRPS por série. Dividir as somas de perdas, como no programa avaliado, produz o mesmo resultado porque os denominadores das duas médias são iguais para cada comparação pareada.
- Doze células série × horizonte × réplica estavam vazias. As 9.999 reamostragens mantiveram pelo menos uma origem para cada uma das 135 combinações série × horizonte. Reproduzimos todas as 60 medianas, contagens de vitórias e pares de percentis 2,5 e 97,5 de intervals.csv (replica/diagnosticos/intervals.csv). A diferença máxima ficou abaixo de 10⁻¹³ ponto percentual.
- O resíduo acrescentado ao ajuste conjunto teve intervalos que incluíram zero nos três horizontes. A localização no estado após tempo e resíduo teve intervalos inteiramente negativos nos três. Essas faixas descrevem a variabilidade das réplicas avaliadas, condicionada às previsões e séries fixadas. Não incorporam a repetição da triagem, dos ajustes ou da seleção de famílias. As bibliotecas de treino se sobrepõem e estas faixas não demonstram equivalência nem estabelecem validade inferencial para novos ecossistemas.

## Lei S

Regeneramos a trajetória da réplica de teste de cada um dos 32 painéis usando a semente e a recursão da lei S. Os 1.728 desfechos e os parâmetros populacionais na emissão coincidiram. Verificamos a admissibilidade do mínimo de validação entre os candidatos registrados de G, T, L e J e os indicadores de convergência. O recálculo dos escores realizados pela sobrevivência da beta deu erro máximo menor que 10⁻¹⁵. A distância quadrática integrada das previsões à lei geradora foi recalculada por quadratura adaptativa de Gauss–Kronrod na sobrevivência, com transformação x = u⁸. O erro máximo frente a lawS.csv (replica/diagnosticos/lawS.csv) foi 6,39 × 10⁻¹⁶ ou menor.

O CRPS médio do oráculo foi 0,00145291854. Os excessos de G, T, L e J foram 50,39%, 74,64%, 41,73% e 76,11%, respectivamente. São diferenças relativas entre médias de perdas de todas as origens, com o oráculo no denominador.

| Contraste | Escolhas com tempo | Parcela da diferença líquida no painel 10 | Parcela da diferença de risco integrado no painel 10 | Amplitude da diferença média excluindo cada painel, em unidades de 10⁻⁴ |
|---|---:|---:|---:|---:|
| T − G | 18/32 | 93,84% | 93,05% | 0,22 a 3,69 |
| J − L | 15/32 | 94,93% | 98,14% | 0,26 a 5,18 |

O painel de índice 10 é o décimo primeiro na numeração iniciada em zero. A emissão do dia 100 prevê o valor do dia 101. Essa observação explica 17,55% de T − G e 20,20% de J − L quando se toma a diferença líquida total como base. A participação de mais de 90% refere-se ao painel inteiro. Na maior divergência entre J e L, 0,074 e 0,300 são médias do componente **positivo**, como 0,317 na lei geradora. As probabilidades atribuídas a zero foram 0,423 e 0,445, contra 0,077 na lei. O modelo J foi selecionado por uma perda de validação menor que a de L dentro do mesmo painel. A estimativa do componente positivo não acionou a salvaguarda de suporte naquela emissão.

Essas diferenças se concentram em um painel, mas o sinal médio persiste ao omitir qualquer painel isolado. A distância à lei geradora também revela concentração. Portanto a variabilidade do desfecho realizado não basta para explicar o contraste. O diagnóstico localiza onde a seleção favoreceu uma opção que generalizou mal. Ele não isola a contribuição dos erros de estimação, da composição da biblioteca ou da escolha de hiperparâmetros. O procedimento de ajuste completo não foi reexecutado nesta auditoria.

## Comparação mensal

Conferimos os mesmos 93 meses e alvos entre o experimento sazonal e a previsão direta. O melhor resultado entre os S-maps escolhidos por validação ocorreu em L e J, com média de 1,559783 ponto percentual. A beta ARMA sazonal obteve 1,443913 ponto percentual. A vantagem relativa de 7,428611% usa o S-map como denominador. O confronto compara previsores completos, não o incremento isolado da média móvel.

