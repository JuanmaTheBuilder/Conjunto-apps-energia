"""Redacción de análisis "ideales" a partir de reglas (sin modelo grande).

Cada función recibe los mismos datos que el resumen y escribe de 3 a 5 frases con cifras tomadas
de esos mismos cálculos, redondeadas igual. Por eso el análisis queda respaldado por el resumen.
Las variantes de redacción se eligen con un generador aleatorio con semilla: el resultado es
reproducible.
"""

from __future__ import annotations

import random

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


def _gwh(kwh: float) -> float:
    return kwh / 1_000_000


def analisis_generacion(mix: pd.DataFrame, rng: DateRange, azar: random.Random) -> str:
    participacion = participacion_por_fuente(mix)
    diario = totales_diarios(mix, "kwh")
    dia_mayor = diario.iloc[int(diario["kwh"].to_numpy().argmax())]
    dia_menor = diario.iloc[int(diario["kwh"].to_numpy().argmin())]
    renovable = porcentaje_renovable(mix)
    principal = participacion.iloc[0]

    frases = [
        azar.choice(
            [
                f"En {rng.days} días el sistema generó {_gwh(total(mix, 'kwh')):.1f} GWh.",
                f"La generación del periodo fue de {_gwh(total(mix, 'kwh')):.1f} GWh "
                f"en {rng.days} días.",
                f"Durante {rng.days} días se generaron {_gwh(total(mix, 'kwh')):.1f} GWh.",
            ]
        ),
    ]
    if renovable >= 50:
        frases.append(
            f"Las fuentes renovables aportaron el {renovable:.1f} % de la energía, "
            "por lo que la matriz fue mayoritariamente renovable."
        )
    else:
        frases.append(
            f"Las fuentes renovables aportaron el {renovable:.1f} % de la energía, "
            "por debajo de la mitad."
        )
    frases.append(
        f"La fuente principal fue {principal['fuente']}, con {principal['porcentaje']:.1f} %."
    )
    if len(participacion) > 1:
        segunda = participacion.iloc[1]
        frases.append(f"Le siguió {segunda['fuente']}, con {segunda['porcentaje']:.1f} %.")
    frases.append(
        f"El día de mayor generación fue el {dia_mayor['fecha']:%Y-%m-%d}, con "
        f"{_gwh(dia_mayor['kwh']):.1f} GWh; el de menor fue el {dia_menor['fecha']:%Y-%m-%d}, "
        f"con {_gwh(dia_menor['kwh']):.1f} GWh."
    )
    return _unir(frases)


def analisis_demanda(demanda: pd.DataFrame, rng: DateRange, azar: random.Random) -> str:
    comercial = total(demanda, "comercial")
    real = total(demanda, "real")
    diferencia = (comercial - real) / real * 100 if real else 0.0
    pico = demanda.iloc[int(demanda["real"].to_numpy().argmax())]
    relacion = "por encima" if diferencia >= 0 else "por debajo"

    frases = [
        f"En {rng.days} días la demanda comercial sumó {_gwh(comercial):.1f} GWh y la real "
        f"{_gwh(real):.1f} GWh.",
        f"La demanda comercial quedó {abs(diferencia):.1f} % {relacion} de la real.",
        f"La hora de mayor demanda real fue {pico['timestamp']:%Y-%m-%d %H}:00, con "
        f"{_gwh(pico['real']):.1f} GWh en esa hora.",
    ]
    return _unir(frases)


def analisis_precio(precio: pd.DataFrame, rng: DateRange, azar: random.Random) -> str:
    extremos = resumen_precio(precio)
    perfil = perfil_horario(precio, "precio")
    hora_cara = perfil.iloc[int(perfil["precio"].to_numpy().argmax())]
    caras = int((precio["precio"] > 2 * extremos.promedio).sum())

    frases = [
        f"El precio promedio de bolsa fue de {extremos.promedio:.0f} COP/kWh en {rng.days} días.",
        f"El precio máximo llegó a {extremos.maximo:.0f} COP/kWh el "
        f"{extremos.hora_maximo:%Y-%m-%d %H}:00, y el mínimo fue {extremos.minimo:.0f} COP/kWh el "
        f"{extremos.hora_minimo:%Y-%m-%d %H}:00.",
        f"Hubo {caras} horas con precio mayor al doble del promedio, de {len(precio)} en total.",
        f"En promedio, la hora más cara del día fue las {int(hora_cara['hora']):02d}:00, con "
        f"{hora_cara['precio']:.0f} COP/kWh.",
    ]
    return _unir(frases)


def _unir(frases: list[str]) -> str:
    """Une las frases en orden lógico. El prompt pide entre 3 y 5."""
    if not 3 <= len(frases) <= 5:
        raise ValueError(f"Un análisis debe tener de 3 a 5 frases, no {len(frases)}")
    return " ".join(frases)
