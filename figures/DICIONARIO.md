# Dados completos para o redesenho das figuras

Ramalho e Rodrigues · análise ARMA–EDM de 18/12/2026. A numeração 1–3 segue as figuras do artigo original de 20 páginas. O cubo e a energia são propostas adicionais. Estes arquivos reutilizam previsões arquivadas, sem recalibrar parâmetros. Os mapas do tamanho de Kish têm [registro próprio](PROTOCOLO_MAPA.md).

## Convenções comuns

- CSV em UTF-8, separador vírgula e ponto decimal. Campos vazios identificam observações ausentes ou cálculos inaplicáveis. Zero é valor válido. Dias e réplicas começam em 1. Na simulação os painéis vão de 0 a 31.
- As perdas são CRPS integrais na escala de proporção. Quanto menor, melhor. A mudança percentual de P contra Q é 100 × (CRPS médio de P / CRPS médio de Q − 1). Valores negativos favorecem P. Somente colunas terminadas em _pp usam pontos percentuais de capacidade, obtidos multiplicando o CRPS por 100. Percentuais relativos e pontos percentuais de capacidade têm escalas diferentes.
- E é a dimensão do vetor. tau é o atraso entre suas coordenadas. theta controla a localização no espaço de estados. H é a meia-vida do desconto no tempo. O valor inf equivale a H infinito, isto é, peso temporal uniforme. Nos arquivos originais do motor, o zero em H codificava esse mesmo caso.
- G é o ajuste global. T permite desconto no tempo. L permite ponderação pelo estado. J permite ambos. O sufixo r acrescenta o erro anterior. São menus de busca. Uma opção com peso constante pode vencer a validação dentro de um menu mais amplo.
- Nos arquivos de previsão, os prefixos B, BM, Z e ZM designam beta, beta com memória de erro, beta inflacionada em zero (ZIB) e ZIB com memória de erro. GLOBAL, TIME, LOCAL e TS identificam G, T, L e J. ANCHOR acrescenta a opção de penalização no menu conjunto e pertence ao controle do ESM.
- Para rótulos, use inglês. Cada comparação conserva o sentido first contra second. No exemplo de consulta, os dias posteriores à emissão servem apenas como contexto retrospectivo. Não use nenhum deles para preencher lacunas.

## 0 · Cubo das estratégias

[0_vertices.csv](0_vertices.csv) indica se cada eixo está disponível no menu e traz os identificadores do microbioma e da energia. [0_arestas.csv](0_arestas.csv) enumera as doze arestas orientadas como modelo ampliado contra modelo restrito. O marcador in_original_table_3 identifica as seis arestas explicitadas na Tabela 3 original. L contra Gr troca dois eixos, portanto é uma diagonal. O S-map gaussiano e a mudança de família preditiva ficam fora do cubo.

## 1 · Uma emissão no microbioma

Série SA_X_0002, réplica 1, dia 58. O valor medido no dia 59 é 0,770637119113573. **As três distribuições originais são G, J e Jr.** L e Lr são alternativas distintas, com H infinito. Os painéis B e C originais usam os pesos de Jr, com E = 3, tau = 2, theta ≈ 0,793854 e H = 10 dias.

| Arquivo | Como usar |
|---|---|
| [1_serie_alvo.csv](1_serie_alvo.csv) | Série de 110 dias. measured indica a presença de medida válida e available_at_issue marca medidas disponíveis na emissão. highlighted indica os dias 54, 56 e 58. Os indicadores issue e target marcam emissão e alvo. Mantenha as lacunas. |
| [1_consulta.csv](1_consulta.csv) | Cada coordenada, data, abundância, logit e logit padronizado pela biblioteca do procedimento. A primeira coordenada é a mais recente. |
| [1_biblioteca.csv](1_biblioteca.csv) | Selecione um único model por vez, em particular Jr para reproduzir B e C. Há 573 linhas por procedimento. replicate e day identificam uma emissão na biblioteca. x1 a x3 são as coordenadas na escala da proporção. target é a resposta em target_day. O modelo Tr usa apenas duas coordenadas. |
| [1_pesos_diarios_Jr.csv](1_pesos_diarios_Jr.csv) | Percentuais por dia já agregados entre as sete réplicas. Cada coluna soma 100. |
| [1_previsoes.csv](1_previsoes.csv) | Parâmetros e escore de cada um dos oito procedimentos ZIB. original_panel_D identifica os três originais. observed é o alvo comum, pi a probabilidade de zero, mu a média da parte positiva, phi a precisão e mean a média total (1 − pi) × mu. positive_fallback sinaliza uso do ajuste global por baixo suporte positivo. |
| [1_cdf.csv](1_cdf.csv) | Funções de distribuição em 1.001 abscissas z. Cada coluna de modelo começa em F(0) = pi. Represente o salto vertical de 0 até pi em z = 0. Realçar esse salto pode exigir um detalhe ampliado. |
| [1_m_theta_H.csv](1_m_theta_H.csv) | Mapa ilustrativo de m e da derivada de log m em relação a theta. Há 22.533 pares, com os valores selecionados assinalados. Não é uma superfície de CRPS. |

Na biblioteca, distance é a distância euclidiana no logit padronizado. relative_distance divide esse valor pela média das distâncias. age_days é a diferença absoluta de dias. O peso state é exp(−2 × theta × relative_distance). O peso time é 2 elevado a −age_days/H. both é o produto bruto, share soma 1 e likelihood_weight soma m. O tamanho de Kish m é o quadrado da soma dos pesos dividido pela soma dos quadrados, calculado nas 573 linhas de cada modelo **antes de agrupar por dia**. São réplicas completas de referência, de modo que pode haver dias posteriores ao dia da consulta.

## 2 · Simulação

G, T, S, TS e M na coluna law são leis geradoras. G é constante, T muda com o tempo, S muda com o estado, TS reúne os dois e M é beta ARMA(2,1) com coeficientes constantes. A letra G na coluna de escores sempre indica o procedimento global. k é o número de réplicas de referência.

- [2_paineis.csv](2_paineis.csv) reúne os CRPS médios de todos os procedimentos disponíveis e do oráculo por lei, k e painel. São 54 alvos por célula, 288 células e 32 painéis por lei. Os k = 3 e 7 de uma mesma lei compartilham alvos e devem permanecer separados. M usa apenas k = 7. O S-map da simulação usa theta positivo em SMAP e zero em linear.
- [2_cubo_k7.csv](2_cubo_k7.csv) dá os oito procedimentos e o oráculo para as 160 combinações do artigo. Os quatro primeiros geradores usam ZIB, M usa beta. [2_resumo.csv](2_resumo.csv) traz médias, excesso relativo à média do oráculo e erros-padrão entre painéis. difference e se_difference correspondem à diferença pareada modelo menos oráculo, em unidades de CRPS.
- [2_coordenadas.csv](2_coordenadas.csv) traz os pontos das cinco leis. Para reproduzir a Figura 2, selecione law = M. O painel A usa local = L e o B usa Lr. O eixo horizontal compara com G, o vertical com Gr. **Laranja significa x < 0 e y > 0**, ou seja, o procedimento local ganha do AR global e perde para o ARMA global. São cinco pontos assim em cada painel de M. Empates nos eixos ficam fora dessa categoria.
- [2_medias_ep.csv](2_medias_ep.csv) oferece duas escalas. Para uma cruz no centro da nuvem percentual, use mean_panel_pct e se_panel_pct, uma linha por eixo. Para reproduzir o contraste em unidades de CRPS do texto, use mean_paired_difference e se_paired_difference. Os erros-padrão são desvios amostrais das 32 observações pareadas divididos pela raiz de 32. change_of_means_pct é a variação relativa das médias, que pode diferir da média das variações percentuais por painel. O erro-padrão destas últimas pertence somente à média por painel.

## 3 · Microbioma

[3_crps_series.csv](3_crps_series.csv) contém 45 alvos × 3 horizontes e os 28 procedimentos. [3_crps_longo.csv](3_crps_longo.csv) organiza os mesmos resultados em 3.780 linhas. Cada média usa as n origens de teste da série, incluindo todas as dobras elegíveis com sete referências. Os totais de origens nos horizontes de 1, 3 e 7 dias são 13.556, 13.464 e 13.028.

[3_contrastes.csv](3_contrastes.csv) dá o eixo do contraste, os quartis, a mediana e as contagens por horizonte. original_row de 1 a 7 recupera as sete linhas da figura anterior. W conta as séries em que o primeiro CRPS é menor. ties e losses contam empates exatos e perdas. A soma é 45. As barras originais mostram os quartis de 25% e 75% entre séries, sem interpretação como intervalo de confiança. Na versão original **laranja indica mediana maior ou igual a zero** e verde-azulado indica mediana negativa. A codificação é diferente da Figura 2.

Os onze comparadores são persistência (PERS), climatologia (CLIM), beta AR (BAR), logit-normal AR (LNAR), ZIB-AR (ZIBAR), S-map clássico (SMAP), sua restrição linear (SMAPLIN), GP-EDM sem e com dia (GP, GPT), Lotka–Volterra composicional (CLV) e boosting (GBM). FREE seleciona por validação entre B_TS e Z_TS sem MA nem penalização. SELECT permite penalização. **FREE e J de família ZIB fixa são diferentes**. Contra o S-map clássico a um dia, FREE dá −6,07% e 35 vitórias. J de ZIB dá −6,19% e 34 vitórias.

## 4 · Energia hidrelétrica

[4_crps_origens.csv](4_crps_origens.csv) contém os escores por emissão issue e data-alvo date, com y observado em proporção. São 93 previsões de um mês, 405 de sete dias, 401 de 30 dias e 397 de 60 dias. Os horizontes em dias têm emissão às segundas-feiras. O mensal usa médias dos meses completos. Um mês e 30 dias são desenhos distintos.

- [4_resumo.csv](4_resumo.csv) dá a média em proporção e em pontos percentuais. Para o gráfico relativo a G use change_vs_G_pct. O denominador em cada horizonte é a média B_GLOBAL do próprio horizonte. A beta ARMA sazonal mensal tem média de 1,444 pp, ou −8,48% contra G. A comparação contra J ou L mensal, ambos com 1,560 pp, usa outro denominador.
- [4_sazonais.csv](4_sazonais.csv) inclui 558 previsões nas mesmas 93 origens mensais. Os finais _20 e _21 significam ordens ARMA(2,0) e ARMA(2,1). mu é média condicional para BARMA e mediana para KARMA e UBXII, como indica location. shape é precisão na beta e parâmetro de forma nas outras duas famílias. As seis colunas correspondentes em 4_crps_origens são escores. A reconstituição histórica de dez passos em outra série ficou fora dessa comparação.
- [4_recursao.csv](4_recursao.csv) separa os três escores mensais exploratórios. A usa o regressor congelado com orçamento de Fisher, frozen reotimiza com o regressor congelado e D reotimiza a recursão inteira. selected registra theta escolhido, igual a zero, e fixed usa theta = 1. Não misture as duas sensibilidades com o procedimento validado.
- [4_escolhas.csv](4_escolhas.csv) traz as escolhas dos menus beta diretos. val é CRPS de validação e m é a mediana no teste. [4_grade_triagem.csv](4_grade_triagem.csv) contém a grade de 28 valores de theta e duas meias-vidas por horizonte. [4_validacao.csv](4_validacao.csv) contém os 110 candidatos efetivamente registrados, com CRPS iterado e one_step quando disponível. lam = 25 pertence ao controle suplementar. O refinamento pode gerar valores fora da grade discreta. Não há superfície preenchida de perdas iteradas em toda a grade.
- [4_m_theta_H.csv](4_m_theta_H.csv) contém tamanhos de Kish na primeira emissão do teste de cada horizonte, com os atrasos selecionados por J. A malha usa os valores de triagem e o theta refinado quando aplicável. Nos dois mapas de suporte, a derivada observada nunca foi positiva além da tolerância numérica. O Teorema 2 permite a possibilidade de aumento com H finito, sem exigir que ocorra neste exemplo.

## Proveniência e verificação

A base observada do microbioma é [Fujita et al. (2022), versão 1](https://doi.org/10.6084/m9.figshare.20653440.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), com filtragem por presença e finitude. A energia provém dos [registros diários do ONS](https://dados.ons.org.br/dataset/ear-diario-por-subsistema), subsistema Sudeste/Centro-Oeste. Os dados de energia usam a versão arquivada do estudo. A seleção sazonal e a simulação são as do manuscrito original.

O programa exportar.py do projeto de análise lê a pasta entrega/codigo da versão ARMA–EDM e grava 25 CSVs nesta estrutura. Os CSVs são autossuficientes para o redesenho. O script de extração depende do arquivo de pesquisa completo apenas para gerar outra cópia. Foram verificados os valores de m gravados, os escores da consulta, as derivadas por diferenças finitas em pontos internos, os agregados das simulações, as origens comuns e os resultados das tabelas de referência. Os dados originais dos painéis 1B, 1D, 2 e 3 também foram confrontados com este recorte.

