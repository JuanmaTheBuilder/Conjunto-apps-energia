"""Tipos básicos del dominio. Sin dependencias externas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

# Identificadores de las métricas de XM que usa el proyecto (verificados contra la API, Sprint 2).
METRIC_GENERACION = "Gene"  # kWh por hora, entidad Recurso (una planta)
METRIC_DEMANDA_COMERCIAL = "DemaCome"  # kWh por hora, entidad Sistema
METRIC_DEMANDA_REAL = "DemaReal"  # kWh por hora, entidad Sistema
METRIC_PRECIO_BOLSA = "PrecBolsNaci"  # COP/kWh por hora, entidad Sistema

ENTITY_RECURSO = "Recurso"
ENTITY_SISTEMA = "Sistema"


@dataclass(frozen=True)
class DateRange:
    """Rango de fechas inclusivo."""

    start: date
    end: date

    def __post_init__(self) -> None:
        if self.start > self.end:
            raise ValueError(f"Rango inválido: inicio {self.start} es posterior a fin {self.end}")

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1
