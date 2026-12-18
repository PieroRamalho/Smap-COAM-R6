# Registro prospectivo local de 18/12/2026 · AR unitário e EDM

Este protocolo antecede os ajustes e a cronometragem desta rodada. Não há registro público ou carimbo de autoridade externa. As versões anteriores e seus resultados já eram conhecidos. O arquivo de instruções de Piero e o PDF de 48 páginas em ../base orientam esta rodada. A lista histórica de alvos é retrospectiva, sem nova seleção por desempenho.

## Dados medidos e avaliação

Usar somente o identificador e conjunto A/B/C de series_info.csv. Recalcular zeros e valores nas seis tabelas de abundância com missing=N, dia e réplica coincidentes e célula finita. Nenhuma interpolação, nem para preencher defasagens. Cada vetor exige exatamente suas coordenadas e o alvo. Haverá oito dobras cíclicas por série e horizonte. Para k=7, validação na réplica seguinte com as seis restantes e teste na excluída com as sete demais completas. Para k=3, validar na seguinte com as três subsequentes e testar com as três seguintes à excluída. Emissões pares (dias 1–110) fora da biblioteca, todos os dias dentro. Horizontes 1, 3 e 7 para k=7 e 1 e 3 para k=3. É transferência entre réplicas, não previsão em tempo real. Documentar dobras sem validação ou teste. Usar semente 18122026, CPU, uma thread BLAS por processo, no máximo dez processos de cálculo. Primeiro cronometrar a primeira série e dobra a h=1, E=20 e tau=1 e E=6 e tau=3, antes da seleção extensa.

Triar E de 1 a 20, tau em 1,2,3,5,7 dias. E=1 não duplica atrasos. Cada candidato precisa de ao menos 80% das origens de E=1 em treino e validação, sem consultar teste. Classificar por CRPS de regressão gaussiana censurada linear com variância residual. Escolher até dois finalistas com interseção que ainda preserve 80% em treino e validação. Comparar os finalistas na interseção e usar a mesma interseção para o teste de todos os métodos. Documentar o custo em cobertura, a escolha simplex por correlação (empates por réplica e dia) e as bordas nominais e disponíveis. Os onze comparadores usam o primeiro par da triagem, com ajuste de parâmetros próprios na validação. Manter previsões por origem. Beta e logit usam recorte 1e-5, zeros originais mantidos no escore. CRPS integral de beta, mistura e gaussiana censurada. Para distribuições empíricas usar a identidade de distâncias, para cLV usar U-estatística de 400 trajetórias, para logit-normal integração numérica. GP e boosting nas duas escalas, escolhidas em validação.

## Critérios congelados da p. 25

Usar variações 100 (média do primeiro / média do segundo − 1) por ASV em origens pareadas. Wilcoxon bilateral, DM com correção HLN e HAC de ordem ceil(h/2)−1, respeitando limites de réplica e lacunas. Testes nominais, sem tratar séries correlacionadas como replicações independentes da comunidade. O horizonte de 7 dias é exploratório.

- H1a. ANCHOR beta vs TIMESTATE beta com sete réplicas tem mediana ≤ +0,5% em todos os horizontes. H1b. Com três, h=1, mediana ≤ −1% e p < 0,05. H1c. Maior ganho com três em mais da metade das séries a h=1.
- H2. ANCHOR ZIB vs ANCHOR beta a h=1. Mais de 30% de zeros medidos exige mediana ≤ −3% e p < 0,05. Nas demais a mediana deve estar entre −2% e +2%.
- H3. SELECT melhora contra cada um dos onze comparadores a 1 e 3 dias, mediana < 0 e p < 0,05 nas 45 séries, sem escolher só comparadores favoráveis.
- H4. TIMESTATE ZIB vs TIME ZIB a h=1 tem mediana ≤ −2%, melhora significativa em pelo menos um terço das séries, mediana negativa no conjunto C.
- H5. Mediana das coberturas de SELECT para o intervalo central de 90% entre 85% e 95% em h=1 e h=3.
- Manter SELECT como seleção entre beta e ZIB com AR sem MA para H1–H5. Mudanças de escore e ajuste são reavaliações dos critérios originais, não repetição literal do motor. Falta de cobertura das 45 séries impede confirmar o critério na população original.

## MA e localização

Avaliar em separado global AR, tempo, estado, tempo e estado, oferta da penalidade centrada no global e modelos com um resíduo causal. Para MA ajustar recursivamente no treino, usar o erro na escala logit observado até a emissão, reiniciar por réplica ou falta de insumo, zero no átomo para a parte positiva. Congelar os resíduos para localização (A), usar centro recursivo compatível em (B). Não confundir com ajuste recursivo local (D). Confrontar global MA vs global AR, local AR vs global MA e local MA vs local AR. Expectativa de maior utilidade da âncora com E≥5 e baixo suporte efetivo, sem declarar ganho por seleção de lambda. A escolha final por família usa seu próprio CRPS de validação e refinamento limitado de theta. Registrar orçamento após cronometragem, antes dos ajustes extensos.

## Simulação e energia

G,T,S,TS seguem a estrutura de oito réplicas por 110 dias da seção 6. Preservar E1–E7 (p. da seção 6, transcrição dos enunciados no arquivo-fonte da base). M é beta ARMA(2,1) de coeficientes constantes no logit, média de equilíbrio −1,9, AR 0,40 e 0,10, MA 0,55, precisão 60. Esperamos que LOCAL AR supere GLOBAL AR por omissão de MA e perca a vantagem contra GLOBAL MA. Relatar falha se qualquer desigualdade não ocorrer. Comparar com o oráculo no CRPS e manter resultados negativos. SM e coordenadas de resíduos são opcionais.

Energia ONS Sudeste/Centro-Oeste. Horizonte diário de 7, 30 e 60 dias, janela estritamente anterior à emissão para ajustar, validar antes do teste, tau=1,7,15,30. Média mensal em meses completos, h=1 mês, tau=1,2,3. Mesmo alvo para beta, Kumaraswamy e Burr XII unitária com MA. Hipótese de trabalho de que desconto no tempo explica mais que estado na série diária. Relatar mudança com MA e tau. Uma comparação harmonizada não é reprodução literal de Ribeiro et al. Conferir desenho e série antes de eventual réplica.

Não copiar resultados antigos. Nenhuma declaração de prioridade antes da busca bibliográfica documentada. A leitura pelos autores não é presumida.

---

## Índice acrescentado no encerramento da rodada de 18/12/2026

O conteúdo anterior à separação corresponde ao [protocolo inicial preservado](registro/protocolo-v1.md), SHA-256 `0b3dbfe765a99dc89406af0de3c991981262215efc64a84e985e791097d49f58`. Este índice retrospectivo reúne os registros locais em seus respectivos estágios.

- [Prioridade do S-map](registro/prioridade.md) antes do piloto.
- [Orçamento e restrições](registro/ajustes-v1.md) após a triagem e antes dos ajustes extensos.
- [Risco do oráculo e grade de quantis](registro/diagnosticos-v1.md) após o início dos ajustes e antes desses diagnósticos.
- [Comparação sazonal e reconstituição histórica](codigo/ribeiro/protocolo.md).
- [Retirada da penalização](registro/remocao-ancora.md) como análise posterior.
- [Nova otimização da energia](registro/energia-v2.md) e [sensibilidade das bibliotecas curtas](registro/curtas-sensibilidade.md) motivadas pelos avisos dos primeiros ajustes.

A [correção da cobertura](registro/verificacao_cobertura.md) resolve um problema de precisão numérica descoberto na verificação. Manteve os critérios e as distribuições preditivas.
