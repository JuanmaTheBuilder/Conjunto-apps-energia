"""Cálculos puros sobre las series de XM (sin Streamlit, sin red).

Estas funciones producen las cifras de los KPI y las que recibirá el modelo de IA (Sprint 4).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from matriz.domain.sources import Fuente

FUENTES_RENOVABLES: frozenset[str] = frozenset(
    {Fuente.HIDRAULICA.value, Fuente.SOLAR.value, Fuente.EOLICA.value, Fuente.BIOMASA.value}
)


@dataclass(frozen=True)
class PrecioResumen:
    promedio: float
    minimo: float
    hora_minimo: datetime
    maximo: float
    hora_maximo: datetime


def total(df: pd.DataFrame, columna: str) -> float:
    """Suma de una columna (kWh, COP, etc.). 0.0 si no hay filas."""
    return float(df[columna].sum()) if len(df) else 0.0


def participacion_por_fuente(mix: pd.DataFrame) -> pd.DataFrame:
    """Columnas: fuente, kwh, porcentaje. Ordenado de mayor a menor aporte."""
    por_fuente: pd.DataFrame = mix.groupby("fuente")["kwh"].sum().reset_index()
    tot = float(por_fuente["kwh"].sum())
    por_fuente["porcentaje"] = (por_fuente["kwh"] / tot * 100) if tot else 0.0
    ordenado: pd.DataFrame = por_fuente.sort_values("kwh", ascending=False).reset_index(drop=True)
    return ordenado


def porcentaje_renovable(mix: pd.DataFrame) -> float:
    """Porcentaje (0–100) de la energía generada que viene de fuentes renovables."""
    tot = total(mix, "kwh")
    if tot == 0:
        return 0.0
    renovable = float(mix.loc[mix["fuente"].isin(FUENTES_RENOVABLES), "kwh"].sum())
    return renovable / tot * 100


def fuente_dominante(mix: pd.DataFrame) -> str | None:
    """La fuente que más energía aportó en el periodo, o None si no hay datos."""
    if mix.empty:
        return None
    participacion = participacion_por_fuente(mix)
    return str(participacion.iloc[0]["fuente"])


def totales_diarios(df: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Suma por día. Columnas: fecha, <columna>."""
    diario: pd.DataFrame = (
        df.assign(fecha=df["timestamp"].dt.normalize())
        .groupby("fecha")[columna]
        .sum()
        .reset_index()
    )
    ordenado: pd.DataFrame = diario.sort_values("fecha").reset_index(drop=True)
    return ordenado


def diario_por_fuente(mix: pd.DataFrame) -> pd.DataFrame:
    """Energía por día y por fuente. Columnas: fecha, fuente, kwh."""
    con_fecha = mix.assign(fecha=mix["timestamp"].dt.normalize())
    diario: pd.DataFrame = (
        con_fecha.groupby(["fecha", "fuente"], as_index=False)
        .agg(kwh=("kwh", "sum"))
        .sort_values(["fecha", "fuente"])
        .reset_index(drop=True)
    )
    return diario


def perfil_horario(df: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Promedio por hora del día (0–23). Columnas: hora, <columna>."""
    horas: pd.DataFrame = (
        df.assign(hora=df["timestamp"].dt.hour).groupby("hora")[columna].mean().reset_index()
    )
    ordenado: pd.DataFrame = horas.sort_values("hora").reset_index(drop=True)
    return ordenado


def hora_de_maximo(df: pd.DataFrame, columna: str) -> datetime:
    """Momento (timestamp) en el que la columna alcanza su máximo."""
    return _momento(df, int(df[columna].to_numpy().argmax()))


def resumen_precio(precio: pd.DataFrame) -> PrecioResumen:
    """Promedio, mínimo y máximo del precio de bolsa, con la hora en que ocurren los extremos."""
    if precio.empty:
        raise ValueError("No hay datos de precio para resumir")
    valores = precio["precio"].to_numpy()
    pos_min = int(valores.argmin())
    pos_max = int(valores.argmax())
    return PrecioResumen(
        promedio=float(valores.mean()),
        minimo=float(valores[pos_min]),
        hora_minimo=_momento(precio, pos_min),
        maximo=float(valores[pos_max]),
        hora_maximo=_momento(precio, pos_max),
    )


def _momento(df: pd.DataFrame, posicion: int) -> datetime:
    marca: datetime = pd.Timestamp(df["timestamp"].iloc[posicion]).to_pydatetime()
    return marca
