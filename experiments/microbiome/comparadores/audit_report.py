"""Render the independent audit from machine-generated records."""
from pathlib import Path
import json
from hashlib import sha256
D=Path(__file__).resolve().parent
def load(n):
    return json.loads((D/(n+".json")).read_text())
engine=load("audit_engine")
screen=load("audit_selection")
for name in ("engine.py","design.py","manifest.csv","folds.csv","screen.csv"):
    assert sha256((D.parent/name).read_bytes()).hexdigest()==engine[name]
assert screen["screen_sha256"]==engine["screen.csv"]
e=engine
report=f"""# Verificação independente do motor local e do desenho das dobras

Este registro interno foi produzido pelo agente encarregado dos comparadores, distinto de quem escreveu `design.py`, `engine.py` e `study.py`. Não constitui revisão externa. Os comparadores em `bench.py` foram desenvolvidos por este verificador e exigem uma segunda leitura por outra pessoa ou agente.

## Origens e seleção

A leitura independente combinou as tabelas brutas por réplica e dia, manteve a marca de qualidade N e a presença de valor finito e conferiu {e["measured"]:,} observações das {e["series"]} séries. O teste independente construiu janelas de defasagens sem interpolação, atravessando apenas dias do mesmo painel. A seleção histórica de quais séries examinar permanece retrospectiva.

As contagens das {e["folds"]:,} dobras e a identidade das {e["manifest_rows"]:,} linhas do manifesto nas {e["eligibility"]:,} dobras utilizáveis com sete réplicas foram reproduzidas. Os testes da biblioteca de sete réplicas incluem {e["test_origins"]["1"]:,}, {e["test_origins"]["3"]:,} e {e["test_origins"]["7"]:,} origens para um, três e sete dias, respectivamente.

Foram recalculados {screen["models"]:,} ajustes da triagem por SVD com outro resolvedor e projeções simplex com desempate lexicográfico. A maior diferença absoluta no CRPS de triagem foi {screen["score_max_abs"]:.3g}, e na correlação simplex foi {screen["rho_max_abs"]:.3g}. A lista ordenada de finalistas mudou em {screen["changed_finalist_order_alt_solver"]} dobras. Os candidatos da triagem são avaliados nas origens admissíveis de cada configuração, sob o limiar de retenção. A interseção comum é exigida na comparação dos finalistas.

## Recursão e derivadas

Em {e["filter_cases"]} casos sintéticos, um laço em tempo de calendário datou as inovações pelo respectivo alvo observado. Para horizonte h, a emissão t recebe o resíduo da previsão emitida em t−h, em cadeias intercaladas. As verificações incluíram zeros, lacunas, reinício por réplica e horizontes de um, três e sete dias. A alteração de valores posteriores à emissão verificada produziu variação máxima {e["future_leakage_max"]:.3g} no resíduo usado nessa emissão. Isso testa o filtro com origens fixas, sem garantir a ausência de todos os possíveis vazamentos em um estudo retrospectivo.

| Quantidade | Maior diferença |
|---|---:|
| Resíduo recursivo absoluto | {e["filter_max_abs"]:.3g} |
| Gradiente adjunto escalonado | {e["adjoint_max_scaled"]:.3g} |
| Objetivo global contra densidades beta | {e["likelihood_abs"]:.3g} |
| Gradiente da verossimilhança global com MA, escalonado | {e["global_ma_gradient_max_scaled"]:.3g} |
| Gradiente beta condicional local, escalonado | {e["local_gradient_max_scaled"]:.3g} |
| Informação contra a transformação da matriz na parametrização de formas | {e["fisher_max_abs"]:.3g} |
| Informação em grade ampla de precisões, escalonada | {e["trigamma_max_scaled"]:.3g} |
| CRPS ZIB contra quadratura da função de distribuição | {e["zib_max_abs"]:.3g} |
| CRPS gaussiano censurado contra quadratura | {e["censored_max_abs"]:.3g} |

O erro escalonado divide a diferença absoluta por um mais o módulo da referência. Gradientes foram comparados por diferenças centrais de quarta ordem em pontos interiores. A verificação condicional não inclui a incerteza de estimação dos parâmetros globais. A informação é verificada no interior e como aproximação numérica para os argumentos recortados. Os testes não demonstram convergência do algoritmo, otimalidade global, validade de testes entre séries dependentes ou consistência estatística.
"""
if (D/"audit_saved.json").exists():
    s=load("audit_saved")
    t=s["micro"]
    u=s["simulation"]
    report+=f"""
## Conferência das previsões salvas

Em {t["folds"]:,} dobras de transferência e {u["folds"]:,} células de simulação, o verificador conferiu {t["choice_rows"]+u["choice_rows"]:,} decisões de validação entre os candidatos efetivamente avaliados. A identidade da escolha foi recalculada por mínimo sob cada restrição, incluindo o desempate. Todas as observações do teste microbiano foram confrontadas com os dados medidos.

A checagem do CRPS usou a identidade de duplicação dos fatores gama em {t["scored"]+u["scored"]:,} perdas salvas, incluindo seleções coincidentes. A diferença máxima foi {s["saved_loss_abs"]:.3g} nos candidatos e {s["oracle_abs"]:.3g} no oráculo de simulação. Os limites centrais da estratégia SELECT apresentaram diferença máxima {s["saved_quantile_abs"]:.3g}, com os indicadores de cobertura conferidos. A diferença máxima nos PIT positivos foi {s["pit_positive_abs"]:.3g}. Nos zeros foi verificado o pertencimento ao intervalo de aleatorização. Esta etapa usa os ajustes e candidatos arquivados, sem reotimizar todas as verossimilhanças.
"""
if (D/"agreement.json").exists():
    a=load("agreement")
    h=load("audit_hyp")
    confirmed=", ".join(k for k,v in a["thresholds"].items() if v is True)
    unknown=", ".join(k for k,v in a["thresholds"].items() if v is False)
    report+=f"""
## Reavaliação independente das hipóteses

O código `audit_hyp.py` verificou a correspondência de observação, dia, réplica, horizonte e dobra entre o estudo e os onze comparadores. Recalculou por série as variações relativas, o teste de postos de Wilcoxon bilateral e as contagens de melhora com Diebold–Mariano e correção HLN. A variância usa as distâncias em dias no interior de cada réplica, sem juntar pares através de lacunas. A coluna signed_permutation constitui uma sensibilidade com distribuição condicional exata dos postos médios e exclusão de zeros. O critério histórico usa o Wilcoxon padrão de SciPy.

A comparação automática com as tabelas de `evaluate.py` confirmou os totais e as decisões em {a["rows"]} contrastes. As diferenças máximas foram {a["median_max_abs"]:.3g} ponto percentual nas medianas e {a["p_max_abs"]:.3g} nos valores de p. Atenderam aos critérios {confirmed}. Ficaram aquém dos critérios {unknown}. A oferta da penalidade teve ganho maior com três réplicas em {h["H1c_count"]} das séries. As medianas das coberturas a um e três dias foram {100*h["H5_median_1"]:.3f}% e {100*h["H5_median_3"]:.3f}%. A interpretação dos testes é nominal diante do compartilhamento de réplicas e da seleção retrospectiva das séries.
"""
report+="""
## Reproduzir

Execute no diretório dos comparadores, com as saídas de todo o estudo disponíveis.

    python -B audit_engine.py
    python -B audit_selection.py
    python -B audit_saved.py
    python -B audit_hyp.py
    python -B compare_reports.py
    python -B audit_report.py

As assinaturas SHA-256 das entradas verificadas e os desvios máximos ficam em `audit_engine.json` e `audit_selection.json`. A checagem de resultados salvos só gera `audit_saved.json` após a presença de todas as dobras. Os números acima usam vírgula como separador de milhares e ponto como separador decimal.
"""
(D/"VERIFICACAO_MOTOR.md").write_text(report,encoding="utf8")

