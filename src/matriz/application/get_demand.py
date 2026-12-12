"""Caso de uso: demanda comercial y real del sistema por hora."""

from __future__ import annotations

import pandas as pd

from matriz.domain.entities import (
    ENTITY_SISTEMA,
    METRIC_DEMANDA_COMERCIAL,
    METRIC_DEMANDA_REAL,
    DateRange,
)
from matriz.domain.ports import XMDataPort


def get_demand(port: XMDataPort, rng: DateRange) -> pd.DataFrame:
    """Devuelve columnas: timestamp, comercial, real (kWh por hora)."""
    comercial = port.hourly(METRIC_DEMANDA_COMERCIAL, ENTITY_SISTEMA, rng)
    real = port.hourly(METRIC_DEMANDA_REAL, ENTITY_SISTEMA, rng)

    # Una sola planta de demanda (Sistema): sumar por hora deja una fila por timestamp.
    comercial_h = comercial.groupby("timestamp").agg(comercial=("value", "sum"))
    real_h = real.groupby("timestamp").agg(real=("value", "sum"))

    unido: pd.DataFrame = comercial_h.join(real_h, how="outer").reset_index()
    return unido.sort_values("timestamp").reset_index(drop=True)
