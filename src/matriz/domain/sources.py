"""Clasificación de las plantas por tipo de fuente de energía.

XM publica `EnerSource` (combustible o recurso detallado). Aquí se agrupa en categorías
más útiles para el dashboard. Lo desconocido va a "Otras" en lugar de fallar.
"""

from __future__ import annotations

from enum import StrEnum


class Fuente(StrEnum):
    HIDRAULICA = "Hidráulica"
    TERMICA_GAS = "Térmica gas"
    TERMICA_CARBON = "Térmica carbón"
    TERMICA_LIQUIDOS = "Térmica líquidos"
    SOLAR = "Solar"
    EOLICA = "Eólica"
    BIOMASA = "Biomasa"
    OTRAS = "Otras"


_MAPA: dict[str, Fuente] = {
    "AGUA": Fuente.HIDRAULICA,
    "GAS": Fuente.TERMICA_GAS,
    "CARBON": Fuente.TERMICA_CARBON,
    "COMBUSTOLEO": Fuente.TERMICA_LIQUIDOS,
    "ACPM": Fuente.TERMICA_LIQUIDOS,
    "JET-A1": Fuente.TERMICA_LIQUIDOS,
    "GLP": Fuente.TERMICA_LIQUIDOS,
    "RAD SOLAR": Fuente.SOLAR,
    "VIENTO": Fuente.EOLICA,
    "BAGAZO": Fuente.BIOMASA,
    "BIOMASA": Fuente.BIOMASA,
    "BIOGAS": Fuente.BIOMASA,
}


def classify_source(ener_source: str | None) -> Fuente:
    """Devuelve la categoría de una fuente de XM (`EnerSource`). Ignora mayúsculas y espacios."""
    if not ener_source:
        return Fuente.OTRAS
    return _MAPA.get(ener_source.strip().upper(), Fuente.OTRAS)
