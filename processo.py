"""Mapeamento de processos: gargalos, retrabalho e horas automatizáveis.

Analisa um log de eventos de processo (um evento por passagem de atividade)
e devolve indicadores objetivos para priorizar automações com IA:

- tempo de ciclo médio dos casos;
- atividade gargalo (maior tempo médio);
- taxa de retrabalho (eventos marcados como retrabalho);
- horas manuais totais e os maiores candidatos a automação.

Stdlib only — zero dependências externas.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from typing import TypedDict

TAXA_AUTOMATIZAVEL = 0.6


class Evento(TypedDict, total=False):
    """Evento de processo (uma atividade executada em um caso)."""

    caso: str
    atividade: str
    inicio: int
    fim: int
    horas_manuais: float
    retrabalho: bool


def tempo_ciclo_medio(eventos: Iterable[Evento]) -> float:
    """Calcula o tempo de ciclo médio por caso (``max(fim) - min(inicio)``).

    Args:
        eventos: Eventos do processo.

    Returns:
        Tempo médio do ciclo em minutos; ``0.0`` se não houver eventos.
    """
    por_caso: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for e in eventos:
        por_caso[e.get("caso", "")].append((e.get("inicio", 0), e.get("fim", 0)))
    if not por_caso:
        return 0.0

    ciclos = [max(f for _, f in itens) - min(i for i, _ in itens) for itens in por_caso.values()]
    return sum(ciclos) / len(ciclos)


def gargalo(eventos: Iterable[Evento]) -> dict[str, str | float]:
    """Identifica a atividade com maior duração média.

    Args:
        eventos: Eventos do processo.

    Returns:
        Dicionário ``{"atividade": ..., "duracao_media": ...}`` ou ``{}``.
    """
    duracoes: dict[str, list[int]] = defaultdict(list)
    for e in eventos:
        duracoes[e.get("atividade", "")].append(e.get("fim", 0) - e.get("inicio", 0))
    if not duracoes:
        return {}
    atividade = max(duracoes, key=lambda nome: sum(duracoes[nome]) / len(duracoes[nome]))
    itens = duracoes[atividade]
    return {"atividade": atividade, "duracao_media": sum(itens) / len(itens)}


def taxa_retrabalho(eventos: Iterable[Evento]) -> float:
    """Calcula a fração de eventos marcados como retrabalho.

    Args:
        eventos: Eventos do processo.

    Returns:
        Fração entre 0 e 1; ``0.0`` se a lista estiver vazia.
    """
    lista = list(eventos)
    if not lista:
        return 0.0
    return sum(1 for e in lista if e.get("retrabalho")) / len(lista)


def horas_manuais_totais(eventos: Iterable[Evento]) -> float:
    """Soma as horas manuais de todos os eventos.

    Args:
        eventos: Eventos do processo.

    Returns:
        Total de horas manuais.
    """
    return float(sum(e.get("horas_manuais", 0.0) for e in eventos))


def oportunidades(eventos: Iterable[Evento], top: int = 3) -> list[dict[str, object]]:
    """Lista as atividades com mais horas manuais e economia estimada.

    Assume que ``TAXA_AUTOMATIZAVEL`` das horas manuais pode ser reduzida com
    automação — premissa explícita, ajustável no código.

    Args:
        eventos: Eventos do processo.
        top: Número de atividades retornadas.

    Returns:
        Lista ordenada por horas manuais decrescentes.
    """
    horas: dict[str, float] = defaultdict(float)
    for e in eventos:
        horas[e.get("atividade", "")] += float(e.get("horas_manuais", 0.0))
    ordenadas = sorted(horas.items(), key=lambda item: (-item[1], item[0]))
    return [
        {
            "atividade": atividade,
            "horas_manuais": round(total, 2),
            "horas_economizaveis": round(total * TAXA_AUTOMATIZAVEL, 2),
        }
        for atividade, total in ordenadas[:top]
    ]


def gerar_relatorio(eventos: Iterable[Evento], top: int = 3) -> dict[str, object]:
    """Monta o relatório consolidado do processo.

    Args:
        eventos: Eventos do processo.
        top: Quantidade de oportunidades no relatório.

    Returns:
        Dicionário com os indicadores calculados.
    """
    lista = list(eventos)
    return {
        "eventos": len(lista),
        "tempo_ciclo_medio_min": round(tempo_ciclo_medio(lista), 2),
        "gargalo": gargalo(lista),
        "taxa_retrabalho": round(taxa_retrabalho(lista), 2),
        "horas_manuais_totais": round(horas_manuais_totais(lista), 2),
        "oportunidades": oportunidades(lista, top=top),
    }


def gerar_relatorio_executivo(relatorio: dict[str, object]) -> str:
    """Monta um 1-pager Markdown para diretoria a partir do relatório.

    Args:
        relatorio: Saída de :func:`gerar_relatorio`.

    Returns:
        Markdown com resumo, oportunidades e próximo passo.
    """
    g = relatorio.get("gargalo")
    gargalo_dict = g if isinstance(g, dict) else {}
    atividade = str(gargalo_dict.get("atividade", "n/d"))
    duracao = gargalo_dict.get("duracao_media", 0)
    oportunidades_raw = relatorio.get("oportunidades")
    oportunidades_lista = oportunidades_raw if isinstance(oportunidades_raw, list) else []

    linhas = [
        "# Relatório executivo — processo",
        "",
        "## Resumo",
        f"- Eventos analisados: {relatorio.get('eventos', 0)}",
        f"- Tempo de ciclo médio: {relatorio.get('tempo_ciclo_medio_min', 0)} min",
        f"- Gargalo: **{atividade}** ({duracao} min)",
        f"- Taxa de retrabalho: {relatorio.get('taxa_retrabalho', 0)}",
        f"- Horas manuais totais: {relatorio.get('horas_manuais_totais', 0)} h",
        "",
        "## Oportunidades de automação",
        "| Atividade | Horas manuais | Horas economizáveis |",
        "| --- | --- | --- |",
    ]
    for item in oportunidades_lista:
        if isinstance(item, dict):
            linhas.append(
                f"| {item.get('atividade', '')} | {item.get('horas_manuais', 0)} "
                f"| {item.get('horas_economizaveis', 0)} |"
            )
    linhas += [
        "",
        "## Próximo passo",
        f"Priorizar a automação de **{atividade}** e validar o ganho com dados reais antes de escalar.",
        "",
    ]
    return "\n".join(linhas)
