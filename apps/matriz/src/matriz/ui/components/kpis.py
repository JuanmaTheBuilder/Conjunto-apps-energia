"""Fila de indicadores clave (KPI)."""

from __future__ import annotations

import streamlit as st


def mostrar_kpis(indicadores: list[tuple[str, str]]) -> None:
    """Muestra una fila de tarjetas. Cada indicador es (etiqueta, valor ya formateado)."""
    columnas = st.columns(len(indicadores))
    for columna, (etiqueta, valor) in zip(columnas, indicadores, strict=True):
        columna.metric(etiqueta, valor)
