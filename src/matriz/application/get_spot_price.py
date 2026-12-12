"""Caso de uso: precio horario de la bolsa de energía nacional."""

from __future__ import annotations

import pandas as pd

from matriz.domain.entities import ENTITY_SISTEMA, METRIC_PRECIO_BOLSA, DateRange
from matriz.domain.ports import XMDataPort


def get_spot_price(port: XMDataPort, rng: DateRange) -> pd.DataFrame:
    """Devuelve columnas: timestamp, precio (COP/kWh)."""
    datos = port.hourly(METRIC_PRECIO_BOLSA, ENTITY_SISTEMA, rng)
    return (
        datos.rename(columns={"value": "precio"})[["timestamp", "precio"]]
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
