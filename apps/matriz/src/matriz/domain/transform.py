"""Transformaciones puras de datos de XM. Sin red ni disco."""

from __future__ import annotations

from datetime import timedelta

import pandas as pd

from matriz.domain.entities import DateRange

HOUR_COLUMNS = [f"Hour{h:02d}" for h in range(1, 25)]


def split_range(rng: DateRange, max_days: int = 31) -> list[DateRange]:
    """Parte un rango en tramos de como máximo `max_days` días (límite de la API de XM)."""
    if max_days < 1:
        raise ValueError("max_days debe ser >= 1")
    tramos: list[DateRange] = []
    inicio = rng.start
    while inicio <= rng.end:
        fin = min(inicio + timedelta(days=max_days - 1), rng.end)
        tramos.append(DateRange(inicio, fin))
        inicio = fin + timedelta(days=1)
    return tramos


def hourly_records_to_frame(items: list[dict[str, object]]) -> pd.DataFrame:
    """Convierte la lista `Items` de la API en un DataFrame ancho: Date, code, Hour01..Hour24.

    La API devuelve los valores como texto; aquí todavía no se convierten.
    """
    filas: list[dict[str, object]] = []
    for item in items:
        fecha = str(item["Date"])
        for entidad in _as_list(item.get("HourlyEntities")):
            valores = _as_dict(entidad.get("Values"))
            fila: dict[str, object] = {"Date": fecha, "code": valores.get("code")}
            for col in HOUR_COLUMNS:
                fila[col] = valores.get(col)
            filas.append(fila)
    return pd.DataFrame(filas, columns=["Date", "code", *HOUR_COLUMNS])


def wide_to_long(df: pd.DataFrame) -> pd.DataFrame:
    """Pasa las columnas Hour01..Hour24 a filas: columnas Date, code, timestamp, value (float).

    `timestamp` es la hora real: la columna Hour01 es 00:00-01:00, es decir, Hour{n} => hora n-1.
    """
    _validar_columnas(df)
    largo = df.melt(
        id_vars=["Date", "code"],
        value_vars=HOUR_COLUMNS,
        var_name="hora",
        value_name="value",
    )
    largo["hora_num"] = largo["hora"].str.removeprefix("Hour").astype(int) - 1
    largo["timestamp"] = pd.to_datetime(largo["Date"]) + pd.to_timedelta(
        largo["hora_num"], unit="h"
    )
    largo["value"] = pd.to_numeric(largo["value"], errors="coerce")
    return (
        largo[["timestamp", "code", "value"]]
        .sort_values(["timestamp", "code"])
        .reset_index(drop=True)
    )


def _validar_columnas(df: pd.DataFrame) -> None:
    faltantes = {"Date", "code", *HOUR_COLUMNS} - set(df.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas para convertir a formato largo: {sorted(faltantes)}")


def _as_list(valor: object) -> list[dict[str, object]]:
    return valor if isinstance(valor, list) else []


def _as_dict(valor: object) -> dict[str, object]:
    return valor if isinstance(valor, dict) else {}
