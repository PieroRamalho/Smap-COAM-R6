# S-map de verossimilhança local para proporções

**Autorregressões no intervalo unitário, termos de média móvel e modelagem dinâmica empírica**  
Piero Ruzzi Ramalho e Diego Samuel Rodrigues

[English](README.md) · [Guia de reprodução](REPRODUCE.md) · [Mapa dos resultados](MAP.md) · [Verificações](VERIFICATION.md) · [Divergências](KNOWN_DIFFERENCES.md)

O que o estado acrescenta à previsão quando já usamos a ponderação temporal e os erros passados? O estudo compara modelos globais e locais em simulações, comunidades microbianas medidas e energia hidrelétrica armazenada. Compare os escores nas mesmas origens. Uma variação relativa negativa favorece o primeiro procedimento.

[Artigo](paper/current/main.pdf) · [Suplemento](paper/current/ESM_1.pdf) · [Modelos e experimentos](experiments/README.md)

Os dois PDFs do Overleaf usam o [modelo Springer Nature](paper/springer/README.md). O [guia de reprodução](REPRODUCE.md#signed-gap-diagnostics-and-overleaf-sources) explica como gerar os fontes do Overleaf e compilar cada documento. A pasta paper/reference preserva a diagramação anterior para a conferência dos resultados.

## Revisão sobre a distância ao nível de quantil mais próximo

A expansão conjunta está no [Teorema 4 e no Corolário 1](paper/current/main.pdf#page=12). A [seção 7.4](paper/current/main.pdf#page=21) separa a comparação de previsões fixas da variação controlada da probabilidade de zero. O [ESM](paper/current/ESM_1.pdf) traz as provas e a sensibilidade ao tamanho do passo. O [protocolo](protocol/DELTA-2026-12-18.md) e a [verificação da revisão](VERIFICATION.md#signed-gap-revision) distinguem os novos diagnósticos dos ajustes originais.

## Como executar

Use Python 3.14.2 em um ambiente virtual ativado, com Tectonic ou XeLaTeX no PATH. Abra a raiz do repositório e execute cada etapa.

```console
python -m pip install -r environment/requirements.txt
python run_all.py --level 1
python run_all.py --level 2 --nproc 10
python -m pytest -q verification
```

O nível 1 reconstitui o texto quantitativo e as figuras a partir das previsões arquivadas e gera `paper/main.pdf` e `paper/ESM_1.pdf`. Funcionou no Windows e no Linux. No nível 2 o Windows reproduziu exatamente os 3.999 escores do recorte. No Linux o reajuste ultrapassou a tolerância. O executor sinaliza a falha e guarda o diagnóstico. Leia [o registro das diferenças](KNOWN_DIFFERENCES.md).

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
| [archive](archive/) | Estruturas antigas preservadas, sem participação na compilação atual |

A licença MIT está proposta para o código dos autores. Ver [condições dos dados](DATA_LICENSES.md), [citação](CITATION.cff) e [proposta de declaração](protocol/DATA_AND_CODE.md). A submissão, a publicação do repositório e a emissão de DOI dependem dos autores.
