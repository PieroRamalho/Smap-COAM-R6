# Pré-registro complementar dos comparadores de energia mensal

Registrado localmente em 18/12/2026 após a consulta aos scripts de Ribeiro et al. e antes de estimar ou avaliar estes modelos. A escolha dos modelos responde à solicitação dos autores e considera resultados já publicados. A análise é retrospectiva. O arquivo de dados, seu período e a divisão de treino e teste eram conhecidos.

## Avaliação harmonizada

1. Usar a série diária local `../ear.csv` do ONS, subsistema Sudeste/Centro-Oeste, SHA-256 `b5e2f287132a502c34574b2101e665ec348ea500be7d98e4cea5e1ef915356e8`. Tomar a média aritmética de cada mês civil completo, em proporções. Verificar datas, lacunas e domínio. Excluir outubro de 2026 por estar incompleto. Nenhuma interpolação.
2. Estimar até dezembro de 2018 inclusive, começando em janeiro de 2000. Fixar os coeficientes. Prever um mês à frente, de janeiro de 2019 a setembro de 2026, incorporando em cada origem apenas os valores e resíduos passados. Mesmos meses e mesmas regressoras para todos. Usar cosseno e seno anuais, com índice inicial 1. O indicador retrospectivo de crise da publicação fica restrito à reconstrução histórica abaixo.
3. Comparar βARMA, KARMA e UBXII-ARMA de ordem (2,1), com intercepto, ligação logit e inovações nessa escala. Os dois primeiros dados condicionam a estimação. Os resíduos iniciais valem zero. Usar a parametrização de média para beta e de mediana para as outras duas famílias. Usar ARMA com as covariáveis removidas das defasagens como nos programas públicos dos autores. Ajustar adicionalmente as três restrições (2,0) no mesmo período para o contraste de média móvel, sem escolher ordem pelo teste.
4. Maximizar a log-verossimilhança condicional numericamente em múltiplos pontos iniciais determinísticos. Limitar a magnitude de MA abaixo de 1 e exigir parâmetros de forma positivos. Registrar convergência, limites e sensibilidade aos inícios. Não ajustar hiperparâmetros no teste. Não há simulação ou aleatoriedade no ajuste.
5. Avaliar o CRPS integral médio nas origens pareadas. Fórmula fechada para a beta. Para as outras duas distribuições, integrar os quadrados da CDF e da sobrevivência nos dois lados da observação por quadratura adaptativa. Conferir com integração de Gauss–Legendre de alta ordem, também para a beta. Exigir diferença absoluta máxima inferior a 1e−7 ou refinar a integração antes de qualquer conclusão. A hipótese direcional exploratória é que a UBXII pode ter CRPS menor que ambas as alternativas pela experiência publicada com erro pontual. Verificar separadamente o sinal do efeito de MA em cada família. Nenhuma vantagem será presumida, nem haverá extrapolação para períodos não testados.
6. Salvar previsões e escores por mês, parâmetros e resumo das médias. Diferença negativa na ordem (2,1) menos (2,0) favorece MA. Não usar as 93 origens adjacentes como réplicas independentes.

## Verificação histórica separada

Se o arquivo dos autores estiver disponível, usar exclusivamente os dados de [Ribeiro et al. (2024)](https://doi.org/10.1007/s40314-023-02513-5) e as especificações finais de [application.r](https://github.com/tatianefribeiro/ubxiiarma/blob/main/application.r). A série nativa de porcentagens mensais de maio de 2000 a agosto de 2019 é distinta da média diária acima. Ajustar as três famílias com p=2 e q=0, seno, cosseno e um indicador para antes de 2002 ou a partir de 2013. Usar uma origem fixa em outubro de 2018, previsões recursivas até dez meses, MSE e MAPE cumulativos no intervalo de 1 a h. A expectativa baseada no resumo publicado é de menor erro da UBXII. Não reajustar no teste. Esta é uma reimplementação em Python dos modelos finais, sem repetir a seleção de ordens. Não reivindicar equivalência de otimizadores nem reprodução numérica da tabela publicada sem conferência externa.

## Ambiente

Executar localmente na CPU, uma única thread de cálculo. Referências, data de execução, versão das dependências, identificador desta especificação e diagnósticos acompanharão a saída. Não haverá envio da série a terceiros.

