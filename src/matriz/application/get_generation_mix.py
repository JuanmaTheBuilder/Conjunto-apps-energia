"""Caso de uso: generación por fuente (hidráulica, térmica, solar…) por hora."""

from __future__ import annotations

import pandas as pd

from matriz.domain.entities import ENTITY_RECURSO, METRIC_GENERACION, DateRange
from matriz.domain.ports import XMDataPort
from matriz.domain.sources import classify_source


def get_generation_mix(port: XMDataPort, rng: DateRange) -> pd.DataFrame:
    """Devuelve columnas: timestamp, fuente, kwh.

    Cruza la generación por planta (`Gene/Recurso`) con el catálogo de recursos para saber
    el tipo de fuente de cada planta, y suma por hora y fuente.
    """
    generacion = port.hourly(METRIC_GENERACION, ENTITY_RECURSO, rng)
    recursos = port.resources()[["Code", "EnerSource"]].drop_duplicates("Code")

    cruce = generacion.merge(recursos, left_on="code", right_on="Code", how="left")
    # Plantas que no están en el catálogo llegan con EnerSource vacío y pasan a "Otras".
    cruce["fuente"] = cruce["EnerSource"].map(lambda s: classify_source(_texto(s)).value)

    resultado: pd.DataFrame = (
        cruce.groupby(["timestamp", "fuente"], as_index=False)
        .agg(kwh=("value", "sum"))
        .sort_values(["timestamp", "fuente"])
        .reset_index(drop=True)
    )
    return resultado


def _texto(valor: object) -> str | None:
    return valor if isinstance(valor, str) else None
