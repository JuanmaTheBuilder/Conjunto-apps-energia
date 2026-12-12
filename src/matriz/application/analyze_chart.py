"""Caso de uso: pedir el análisis de un gráfico y revisar que sus cifras estén respaldadas."""

from __future__ import annotations

from dataclasses import dataclass

from matriz.domain.errors import AnalystUnavailable
from matriz.domain.grounding import cifras_sin_respaldo
from matriz.domain.ports import AnalystPort
from matriz.domain.summary import ChartSummary


@dataclass(frozen=True)
class ResultadoAnalisis:
    """Texto del análisis, o el motivo por el que no hay. `sin_respaldo` lista cifras a revisar."""

    texto: str | None
    motivo: str | None
    sin_respaldo: tuple[str, ...]


def analyze_chart(analyst: AnalystPort, resumen: ChartSummary) -> ResultadoAnalisis:
    try:
        texto = analyst.analyze(resumen)
    except AnalystUnavailable as exc:
        return ResultadoAnalisis(texto=None, motivo=str(exc), sin_respaldo=())
    return ResultadoAnalisis(
        texto=texto,
        motivo=None,
        sin_respaldo=tuple(cifras_sin_respaldo(texto, resumen)),
    )
