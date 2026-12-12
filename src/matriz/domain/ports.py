"""Puertos: contratos que el dominio necesita del exterior. Implementados en `infrastructure`."""

from __future__ import annotations

from typing import Protocol

import pandas as pd

from matriz.domain.entities import DateRange
from matriz.domain.summary import ChartSummary


class AnalystPort(Protocol):
    """Modelo de IA que redacta el análisis de un gráfico a partir de su resumen."""

    def analyze(self, resumen: ChartSummary) -> str:
        """Texto del análisis. Lanza AnalystUnavailable si el modelo no puede responder."""
        ...


class XMDataPort(Protocol):
    """Fuente de datos de XM. Devuelve datos ya en formato largo o como listados."""

    def hourly(self, metric: str, entity: str, rng: DateRange) -> pd.DataFrame:
        """Serie horaria en formato largo: columnas timestamp, code, value."""
        ...

    def resources(self) -> pd.DataFrame:
        """Catálogo de recursos (plantas): Code, Name, Type, EnerSource, ..."""
        ...
