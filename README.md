# mapeamento-processo

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_mapeamento-processo/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_mapeamento-processo/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-11%20passed-brightgreen)

Mapeamento de processo a partir de eventos: tempo de ciclo, gargalo, taxa de
retrabalho, horas manuais e candidatos a automação. Stdlib only — zero
dependências externas.

## Em 30 segundos

- **Problema:** sem medir o processo, priorizar automação vira aposta.
- **Decisão:** derivar indicadores objetivos dos eventos (ciclo médio, gargalo, retrabalho, horas manuais) e estimar horas economizáveis com premissa explícita de 60%.
- **Prova:** relatório JSON consolidado gerado pela demo + 9 testes offline.
- **Limitação:** assume eventos já coletados; não faz mineração de processo completa.

## Como rodar

```bash
python run.py
```

Testes:

```bash
python -m pytest -q --cov=processo --cov-report=term
```

## O que prova

- Transforma um log simples de eventos em **indicadores acionáveis** para priorizar automação
- Identifica **gargalo** por duração média e **retrabalho** por fração de eventos
- Estima horas economizáveis por atividade (premissa explícita de 60% automatizável)
- Relatório consolidado em JSON; 9 testes offline

## Output real

```text
$ python run.py
{
  "eventos": 7,
  "tempo_ciclo_medio_min": 115.0,
  "gargalo": {
    "atividade": "execucao",
    "duracao_media": 50.0
  },
  "taxa_retrabalho": 0.14,
  "horas_manuais_totais": 4.5,
  "oportunidades": [
    {
      "atividade": "execucao",
      "horas_manuais": 2.2,
      "horas_economizaveis": 1.32
    },
    {
      "atividade": "triagem",
      "horas_manuais": 1.1,
      "horas_economizaveis": 0.66
    },
    {
      "atividade": "retrabalho",
      "horas_manuais": 0.8,
      "horas_economizaveis": 0.48
    }
  ]
}
```

## Relatório executivo (proposta 28 absorvida)

`gerar_relatorio_executivo(relatorio)` converte o relatório JSON em um **1-pager
Markdown para diretoria**: resumo (eventos, ciclo, gargalo, retrabalho, horas),
tabela de oportunidades e próximo passo. Sem jargão — feito para explicar a
decisão a quem não lê código.

## Limitação

Não lê logs de sistema nem faz mineração de processos completa (dependências
entre atividades); assume eventos já coletados. Próximo passo: ingestão de CSV
e gráfico de fluxo.

## Estrutura

```text
processo.py     # indicadores de processo
run.py          # demo offline
test_processo.py
```
