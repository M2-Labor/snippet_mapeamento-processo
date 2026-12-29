"""Demo offline do mapeamento de processos.

Uso::

    python run.py
"""

from __future__ import annotations

import json

from processo import Evento, gerar_relatorio, gerar_relatorio_executivo

EVENTOS: list[Evento] = [
    {"caso": "A", "atividade": "abertura", "inicio": 0, "fim": 10, "horas_manuais": 0.2},
    {"caso": "A", "atividade": "triagem", "inicio": 10, "fim": 40, "horas_manuais": 0.5},
    {"caso": "A", "atividade": "execucao", "inicio": 40, "fim": 100, "horas_manuais": 1.0},
    {"caso": "B", "atividade": "abertura", "inicio": 0, "fim": 8, "horas_manuais": 0.2},
    {"caso": "B", "atividade": "triagem", "inicio": 8, "fim": 50, "horas_manuais": 0.6},
    {"caso": "B", "atividade": "execucao", "inicio": 50, "fim": 90, "horas_manuais": 1.2},
    {
        "caso": "B",
        "atividade": "retrabalho",
        "inicio": 90,
        "fim": 130,
        "horas_manuais": 0.8,
        "retrabalho": True,
    },
]


def main() -> int:
    """Executa a demo e imprime o relatório.

    Returns:
        ``0`` em sucesso.
    """
    relatorio = gerar_relatorio(EVENTOS)
    print(json.dumps(relatorio, indent=2, ensure_ascii=False))
    print("--- 1-pager executivo ---")
    print(gerar_relatorio_executivo(relatorio))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
