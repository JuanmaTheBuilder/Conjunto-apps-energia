"""Analista nulo: se usa cuando la IA está desactivada. La app sigue funcionando sin análisis."""

from __future__ import annotations

from matriz.domain.errors import AnalystUnavailable
from matriz.domain.summary import ChartSummary


class NullAnalyst:
    """Implementa AnalystPort sin modelo: siempre avisa que la IA no está disponible."""

    def analyze(self, resumen: ChartSummary) -> str:
        raise AnalystUnavailable("la IA está desactivada (ANALYST_BACKEND=null).")
