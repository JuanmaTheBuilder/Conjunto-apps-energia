"""Resúmenes de cada gráfico: lo ÚNICO que recibe el modelo de IA (nunca datos crudos).

Cada función calcula las cifras con `metrics` y las escribe como líneas cortas. El mismo
resumen sirve a la app y al dataset de entrenamiento, así que ambos ven lo mismo.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from matriz.domain.entities import DateRange
from matriz.domain.metrics import (
    participacion_por_fuente,
    perfil_horario,
    porcentaje_renovable,
    resumen_precio,
    total,
    totales_diarios,
)


@dataclass(frozen=True)
class ChartSummary:
    titulo: str
    lineas: tuple[str, ...]

    def as_text(self) -> str:
        """Texto plano del resumen, listo para el prompt."""
        return f"{self.titulo}\n" + "\n".join(f"- {linea}" for linea in self.lineas)


def resumen_generacion(mix: pd.DataFrame, rng: DateRange) -> ChartSummary:
    """Resumen de la generación por fuente en el periodo."""
    if mix.empty:
        raise ValueError("No hay datos de generación para resumir")
    participacion = participacion_por_fuente(mix)
    diario = totales_diarios(mix, "kwh")
    dia_mayor = diario.iloc[int(diario["kwh"].to_numpy().argmax())]
    dia_menor = diario.iloc[int(diario["kwh"].to_numpy().argmin())]

    lineas = [
        _periodo(rng),
        f"Energía generada en el periodo: {_gwh(total(mix, 'kwh'))}.",
        f"Participación renovable: {porcentaje_renovable(mix):.1f} %.",
    ]
    for _, fila in participacion.iterrows():
        lineas.append(f"{fila['fuente']}: {fila['porcentaje']:.1f} % ({_gwh(fila['kwh'])}).")
    lineas.append(
        f"Día con mayor generación: {dia_mayor['fecha']:%Y-%m-%d} con {_gwh(dia_mayor['kwh'])}."
    )
    lineas.append(
        f"Día con menor generación: {dia_menor['fecha']:%Y-%m-%d} con {_gwh(dia_menor['kwh'])}."
    )
    return ChartSummary("Generación por fuente", tuple(lineas))


def resumen_demanda(demanda: pd.DataFrame, rng: DateRange) -> ChartSummary:
    """Resumen de la demanda comercial frente a la real en el periodo."""
    if demanda.empty:
        raise ValueError("No hay datos de demanda para resumir")
    comercial = total(demanda, "comercial")
    real = total(demanda, "real")
    diferencia = (comercial - real) / real * 100 if real else 0.0
    pico = demanda.iloc[int(demanda["real"].to_numpy().argmax())]

    lineas = [
        _periodo(rng),
        f"Demanda comercial total: {_gwh(comercial)}.",
        f"Demanda real total: {_gwh(real)}.",
        f"Diferencia de la demanda comercial frente a la real: {diferencia:+.1f} %.",
        (
            f"Hora de mayor demanda real: {pico['timestamp']:%Y-%m-%d %H}:00 "
            f"con {_gwh(pico['real'])} en esa hora."
        ),
    ]
    return ChartSummary("Demanda de energía", tuple(lineas))


def resumen_precio_bolsa(precio: pd.DataFrame, rng: DateRange) -> ChartSummary:
    """Resumen del precio horario de bolsa en el periodo, con el perfil del día."""
    extremos = resumen_precio(precio)
    promedio = extremos.promedio
    perfil = perfil_horario(precio, "precio")
    hora_cara = perfil.iloc[int(perfil["precio"].to_numpy().argmax())]
    horas_caras = int((precio["precio"] > 2 * promedio).sum())

    lineas = [
        _periodo(rng),
        f"Precio promedio: {promedio:.0f} COP/kWh.",
        (
            f"Precio máximo: {extremos.maximo:.0f} COP/kWh "
            f"a las {extremos.hora_maximo:%Y-%m-%d %H}:00."
        ),
        (
            f"Precio mínimo: {extremos.minimo:.0f} COP/kWh "
            f"a las {extremos.hora_minimo:%Y-%m-%d %H}:00."
        ),
        (
            f"Hora del día con precio promedio más alto: {int(hora_cara['hora']):02d}:00 "
            f"({hora_cara['precio']:.0f} COP/kWh)."
        ),
        f"Horas con precio mayor al doble del promedio: {horas_caras} de {len(precio)}.",
    ]
    return ChartSummary("Precio de bolsa", tuple(lineas))


def _periodo(rng: DateRange) -> str:
    return f"Periodo: {rng.start:%Y-%m-%d} a {rng.end:%Y-%m-%d} ({rng.days} días)."


def _gwh(kwh: float) -> str:
    return f"{kwh / 1_000_000:.1f} GWh"
