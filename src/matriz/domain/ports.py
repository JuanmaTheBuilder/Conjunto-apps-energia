"""Puertos: contratos que el dominio necesita del exterior. Implementados en `infrastructure`."""

from __future__ import annotations

from typing import Protocol

import pandas as pd

from matriz.domain.entities import DateRange


class XMDataPort(Protocol):
    """Fuente de datos de XM. Devuelve datos ya en formato largo o como listados."""

    def hourly(self, metric: str, entity: str, rng: DateRange) -> pd.DataFrame:
        """Serie horaria en formato largo: columnas timestamp, code, value."""
        ...

    def resources(self) -> pd.DataFrame:
        """Catálogo de recursos (plantas): Code, Name, Type, EnerSource, ..."""
        ...
