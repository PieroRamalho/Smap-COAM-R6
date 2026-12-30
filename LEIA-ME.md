# S-map de verossimilhança local para proporções

**Autorregressões no intervalo unitário, termos de média móvel e modelagem dinâmica empírica**  
Piero Ruzzi Ramalho e Diego Samuel Rodrigues

[English](README.md) · [Guia de reprodução](REPRODUCE.md) · [Mapa dos resultados](MAP.md) · [Verificações](VERIFICATION.md) · [Divergências](KNOWN_DIFFERENCES.md)

O que o estado acrescenta à previsão quando já usamos a ponderação temporal e os erros passados? O estudo compara modelos globais e locais em simulações, comunidades microbianas medidas e energia hidrelétrica armazenada. Compare os escores nas mesmas origens. Uma variação relativa negativa favorece o primeiro procedimento.

[Artigo](paper/current/main.pdf) · [Suplemento](paper/current/ESM_1.pdf) · [Modelos e experimentos](experiments/README.md)

Os dois PDFs do Overleaf usam o [modelo Springer Nature](paper/springer/README.md). O [guia de reprodução](REPRODUCE.md#signed-gap-diagnostics-and-overleaf-sources) explica como gerar os fontes do Overleaf e compilar cada documento. A pasta paper/reference preserva a diagramação anterior para a conferência dos resultados.

## Revisão de 30 de dezembro de 2026

- O texto separa o ARMA global, estimado por recursão, dos ajustes locais com erros fixos, e diz o que o Teorema 1 exclui ([lista do que entrou](protocol/REVIEW-2026-12-30.md)).
- Resultados novos, com as previsões arquivadas: erros-padrão das diferenças simuladas (Tabela S7), intervalos para a energia armazenada (Tabelas 10 e S14) e efeito da representação dos zeros nas outras comparações (Seção 7.6).
- O estudo microbiano foi repetido sem imputação (Tabela S4). O ganho dos pesos de estado continua. O do erro passado no modelo global a um dia, não.
- A regra que escolheu as 45 séries está documentada e testada (Tabela S1).

## Revisão de 22 e 23 de dezembro de 2026

- As defasagens ausentes são preenchidas por um beta ARMA(2,1) com zeros, estimado na biblioteca ([protocolo](protocol/IMPUTATION-2026-12-22.md)). Todos os resultados microbianos foram recalculados.
- Há dois controles novos ([protocolo](protocol/CONTROLS-2026-12-22.md)). Com indicadores de zero no preditor, o ganho dos pesos de estado desaparece em um e sete dias e é pequeno em três (Seção 7.5, Tabelas S11 e S12). Com o estado limitado, as leis simuladas deixam de colapsar para zero (Tabela S6).
- Todas as tabelas e números calculados dos dois documentos saem das previsões arquivadas. O reajuste em outra máquina é aceito por uma [regra explícita de concordância](KNOWN_DIFFERENCES.md#agreement-between-machines).

## Revisão sobre a distância ao nível de quantil mais próximo

A expansão conjunta está no [Teorema 2 e no Corolário 1](paper/current/main.pdf). A [seção 7.7](paper/current/main.pdf) separa a comparação de previsões fixas da variação controlada da probabilidade de zero. O [ESM](paper/current/ESM_1.pdf) traz as provas e a sensibilidade ao tamanho do passo. O [protocolo](protocol/DELTA-2026-12-18.md) e a [verificação da revisão](VERIFICATION.md#signed-gap-revision) distinguem os novos diagnósticos dos ajustes originais.

## Como executar

Use Python 3.14.2 em um ambiente virtual ativado, com Tectonic ou XeLaTeX no PATH. Abra a raiz do repositório e execute cada etapa.

```console
python -m pip install -r environment/requirements.txt
python run_all.py --level 1
python run_all.py --level 2 --nproc 10
python -m pytest -q verification
```

O nível 1 reconstitui o texto quantitativo e as figuras a partir das previsões arquivadas e gera `paper/main.pdf` e `paper/ESM_1.pdf`. Funcionou no Windows e no Linux. No nível 2 são reajustados três recortes, com 4.242 escores. O reajuste é aceito quando no máximo 0,2% dos escores mudam mais de 2e-5 e nenhuma média muda mais de 5e-6. O executor sinaliza a falha e guarda o diagnóstico. Leia [o registro das diferenças](KNOWN_DIFFERENCES.md).

O nível 3 usa `python run_all.py --level 3 --nproc 10`. A recuperação das fontes requer internet. A verificação integral do estudo original no Windows levou 34 min 12 s com dez processos e consumiu 4,02 horas de CPU. Os 1.895.190 valores de CRPS integral e as 27.112 perdas na grade de 39 níveis foram idênticos aos arquivados. A série de outubro do ONS está preservada. Veja os [tempos por etapa](VERIFICATION.md) e o [guia](REPRODUCE.md). Não substitua a versão histórica da série pela versão atual.

## Onde encontrar cada parte

| Pasta | Conteúdo |
|---|---|
| [environment](environment/) e [config](config/) | Versões fixadas, receita de Linux e configurações YAML |
| [src/smaplocal](src/smaplocal/) | Verossimilhanças, filtro de erros, pesos, CRPS e seleção |
| [experiments](experiments/) | Simulação, transferência microbiana, onze comparadores, energia e sensibilidades |
| [data](data/README.md) | Medições, obtenção das fontes públicas e série histórica do ONS |
| [results](results/README.md) | Escores e parâmetros por origem, com SHA-256 |
| [exports](exports/) | Agregação, reamostragem e geração do LaTeX |
| [paper](paper/) | Fontes, versões de referência e compilação do artigo e do ESM |
| [figures](figures/README.md) | Três figuras atuais, suas versões anteriores e seis alternativas |
| [verification](verification/) | Testes, exceções e pareceres técnicos de verificação |
| [protocol](protocol/HISTORY.md) | Hipóteses, pré-registros locais, evolução e decisões |
| [archive](archive/) | Estruturas antigas e a [teoria da penalidade descartada](archive/penalty/properties.tex), sem participação na compilação atual |

A licença MIT está proposta para o código dos autores. Ver [condições dos dados](DATA_LICENSES.md), [citação](CITATION.cff) e [proposta de declaração](protocol/DATA_AND_CODE.md). A licença, a submissão e a emissão de DOI dependem da aprovação dos autores.
