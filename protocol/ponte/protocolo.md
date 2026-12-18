# Ponte retrospectiva entre a reestimação medida anterior e o método atual

18/12/2026. Registro local anterior à execução deste diagnóstico, motivado pelo comentário sobre a diferença entre −1,73% e −8,72%. Os dois resultados já eram conhecidos. É uma análise de sensibilidade exploratória. O artigo anterior e a antiga auditoria são fontes de contraste, sem reutilização dos seus números como estimativas atuais.

## Escopo fixado antes dos cálculos

Comparar J e T em ZIB sem MA, horizonte de um dia, sete réplicas de referência, penalização local zero. Usar como referência a tabela S3 anterior do reajuste mascarado em 11.513 origens, preservando a ausência de razão para uma série com denominador nulo. A unidade primária de sumarização é a série. Mediana de 100 × (média das perdas de J / média das perdas de T − 1), estritamente negativo favorece J. Reportar também as médias absolutas por origem, contagens de origens e de séries com razão definida. Cruzar por série, réplica de teste, dobra e dia de emissão conferindo o alvo medido. Observar separadamente a mudança de seleção de E nos arquivos por dobra da análise anterior. Para a ponte calcular o resultado antigo e o novo nas origens comuns, restringindo as razões aos denominadores positivos dos dois lados. Separar, se possível, o impacto de trocar S39 por CRPS na avaliação de previsões fixas do método atual, incluindo o caso de denominador nulo. Comparar os escores agregados de T e J entre versões no mesmo conjunto e critério. A aditividade de medianas de razões não será presumida.

## Restrição de tau no novo motor

Executar uma versão com o único atraso permitido tau=1 nas mesmas séries, horizonte, dobras e corte de 80%, usando os mesmos dois finalistas quando disponíveis, mesma validação interna por CRPS e mesma configuração de ajuste ZIB sem MA. Comparar nas interseções de origens e verificar reprodutibilidade do controle quando as seleções de finalistas forem iguais. Se houver orçamento, uma segunda análise usará E por dobra histórico para todos os procedimentos no novo motor, sem retunar E e preservando tau=1. Qualquer comparação inclui mudanças na composição da biblioteca devidas à restrição. A comparação dos dois procedimentos é de previsão fora da amostra. Não se atribui causalmente o salto a um mecanismo não isolado.

