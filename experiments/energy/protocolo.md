# Sensibilidade da validação da energia diária

18/12/2026. Plano local escrito antes das execuções adicionais. O desempenho de 2018 já era conhecido. A análise foi solicitada após a leitura do manuscrito, com finalidade exploratória.

Pergunta. O desempenho relativo do desconto temporal e da localização no estado muda ao selecionar os modelos em janelas anteriores? A hipótese é que o desconto temporal ocasionalmente favorecido pela validação de 2018 não se sustente em todos os outros anos. Os sinais encontrados serão publicados com as coincidências de seleção, sem escolher uma janela vencedora para substituir a original.

- Usar os dados, origem às segundas, horizonte diário de 7, 30 e 60 dias e motor da segunda rodada da energia. O corte para reajuste e avaliação continua 01/01/2019 e os alvos de teste devem coincidir linha por linha em todas as janelas.
- Repetir a triagem e a validação separadamente em 2015, 2016, 2017 e 2018. Cada janela usa para treino os alvos observados até 1º de janeiro daquele ano. Admitir emissões a partir de 1º de janeiro com alvos disponíveis até 1º de janeiro do ano seguinte. Repetir também com uma janela única de quatro anos, 2015–2018, com treino até 1º de janeiro de 2015 e alvos disponíveis até 1º de janeiro de 2019.
- Seleção por CRPS integral com os mesmos filtros de admissibilidade, E, τ, θ e meias-vidas. A biblioteca é congelada para validar a janela inteira. Uma vez escolhidos os parâmetros de cada procedimento, reajustar nas informações disponíveis até o início de 2019. O estado e a história dos resíduos usam medições disponíveis em cada emissão. O horário de corte é comum, mas o número de linhas de reajuste depende dos atrasos selecionados.
- Avaliar G, T, L, J com e sem o resíduo. Reportar 100 × (CRPS médio de T, L ou J / CRPS médio de G − 1) dentro de cada bloco. Mudança negativa favorece a localização. Preservar sinais, zeros, escolhas na borda e falhas dos otimizadores. A penalização opcional ficará apenas nos registros de execução. A rotina de seleção utilizada na segunda rodada inclui essa opção em menu próprio.
- Verificar por repetição completa os valores da validação de 2018. Resultados são comparações pareadas descritivas no mesmo teste. Não tratar as janelas como repetições independentes nem inferir mecanismos físicos. Não confundir a janela conjunta com média de quatro validações rolantes.
- Comando em Windows, a partir desta pasta, com o Python do projeto e uma thread BLAS por processo. `python -B years.py`. Sem aleatoriedade. O arquivo `tables.py` fará as verificações e gerará as tabelas.

