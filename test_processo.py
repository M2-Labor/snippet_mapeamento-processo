"""Testes offline do mapeamento de processos."""

from __future__ import annotations

from processo import (
    Evento,
    gargalo,
    gerar_relatorio,
    gerar_relatorio_executivo,
    horas_manuais_totais,
    oportunidades,
    taxa_retrabalho,
    tempo_ciclo_medio,
)

EVENTOS: list[Evento] = [
    {"caso": "A", "atividade": "abertura", "inicio": 0, "fim": 10, "horas_manuais": 0.2},
    {"caso": "A", "atividade": "execucao", "inicio": 10, "fim": 70, "horas_manuais": 1.0},
    {"caso": "B", "atividade": "abertura", "inicio": 0, "fim": 8, "horas_manuais": 0.2},
    {"caso": "B", "atividade": "execucao", "inicio": 8, "fim": 48, "horas_manuais": 1.0},
    {
        "caso": "B",
        "atividade": "retrabalho",
        "inicio": 48,
        "fim": 60,
        "horas_manuais": 0.5,
        "retrabalho": True,
    },
]


def test_tempo_ciclo_medio() -> None:
    """Ciclo médio considera max(fim)-min(inicio) por caso (A=70, B=60)."""
    assert tempo_ciclo_medio(EVENTOS) == 65.0


def test_tempo_ciclo_vazio() -> None:
    """Sem eventos, ciclo médio é 0."""
    assert tempo_ciclo_medio([]) == 0.0


def test_gargalo_identifica_atividade_mais_lenta() -> None:
    """Execução tem a maior duração média (50 min)."""
    resultado = gargalo(EVENTOS)
    assert resultado["atividade"] == "execucao"
    assert resultado["duracao_media"] == 50.0


def test_gargalo_vazio() -> None:
    """Sem eventos, gargalo é um dicionário vazio."""
    assert gargalo([]) == {}


def test_taxa_retrabalho() -> None:
    """Um de cinco eventos é retrabalho."""
    assert taxa_retrabalho(EVENTOS) == 0.2


def test_taxa_retrabalho_vazia() -> None:
    """Sem eventos, taxa de retrabalho é 0."""
    assert taxa_retrabalho([]) == 0.0


def test_horas_manuais_totais() -> None:
    """Soma das horas manuais dos eventos."""
    assert horas_manuais_totais(EVENTOS) == 2.9


def test_oportunidades_ordena_por_horas() -> None:
    """Execução lidera as oportunidades com economia de 60%."""
    tops = oportunidades(EVENTOS, top=1)
    assert tops[0]["atividade"] == "execucao"
    assert tops[0]["horas_manuais"] == 2.0
    assert tops[0]["horas_economizaveis"] == 1.2


def test_relatorio_consolidado() -> None:
    """Relatório contém todos os indicadores."""
    relatorio = gerar_relatorio(EVENTOS)
    assert relatorio["eventos"] == 5
    assert relatorio["tempo_ciclo_medio_min"] == 65.0
    assert relatorio["taxa_retrabalho"] == 0.2
    assert relatorio["horas_manuais_totais"] == 2.9


def test_relatorio_executivo() -> None:
    """1-pager traz gargalo, oportunidade e próximo passo."""
    markdown = gerar_relatorio_executivo(gerar_relatorio(EVENTOS))
    assert "# Relatório executivo — processo" in markdown
    assert "Gargalo: **execucao**" in markdown
    assert "| execucao | 2.0 | 1.2 |" in markdown
    assert "Priorizar a automação de **execucao**" in markdown


def test_relatorio_executivo_vazio() -> None:
    """Relatório vazio não quebra a geração."""
    markdown = gerar_relatorio_executivo({})
    assert "Gargalo: **n/d**" in markdown
