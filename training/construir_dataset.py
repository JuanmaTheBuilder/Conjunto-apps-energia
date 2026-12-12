"""Construye los archivos de entrenamiento y de evaluación con datos reales de XM.

Uso (desde la raíz del repositorio):
    .venv\\Scripts\\python.exe -m training.construir_dataset

Salida:
    training/data/train.jsonl  -> ~1.000 ejemplos en formato de chat (sistema, usuario, asistente).
    training/data/eval.jsonl   -> 20 casos de noviembre 2026 (mes que NO está en el entrenamiento).

Cada ejemplo usa el mismo resumen que la app (domain/summary) y el mismo prompt (domain/prompts).
Como el análisis sale de las mismas cifras, todo número del análisis está respaldado por el resumen.
"""

from __future__ import annotations

import argparse
import calendar
import json
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pandas as pd

from matriz.application.get_demand import get_demand
from matriz.application.get_generation_mix import get_generation_mix
from matriz.application.get_spot_price import get_spot_price
from matriz.composition import Container, build_container
from matriz.config import load_settings
from matriz.domain.entities import DateRange
from matriz.domain.grounding import cifras_sin_respaldo
from matriz.domain.prompts import mensajes_para
from matriz.domain.summary import (
    ChartSummary,
    resumen_demanda,
    resumen_generacion,
    resumen_precio_bolsa,
)
from training.plantillas import analisis_demanda, analisis_generacion, analisis_precio

SEMILLA = 42
PRIMER_MES_ENTRENAMIENTO = date(2024, 12, 1)
ULTIMO_MES_ENTRENAMIENTO = date(2026, 10, 1)
MES_EVALUACION = date(2026, 11, 1)
VENTANA_MIN_DIAS = 7
VENTANA_MAX_DIAS = 28
EJEMPLOS_POR_TIPO_Y_MES = 15
CASOS_EVALUACION = {"generacion": 7, "demanda": 7, "precio": 6}
TIPOS = ("generacion", "demanda", "precio")
SALIDA = Path(__file__).parent / "data"


@dataclass(frozen=True)
class DatosMes:
    """Datos de un mes completo, ya convertidos a formato largo."""

    rango: DateRange
    mix: pd.DataFrame
    demanda: pd.DataFrame
    precio: pd.DataFrame


def construir_ejemplo(
    tipo: str, datos: DatosMes, rng: DateRange, azar: random.Random
) -> tuple[ChartSummary, str]:
    """Resumen y análisis ideal de un tipo de gráfico en un periodo."""
    if tipo == "generacion":
        mix = _en_periodo(datos.mix, rng)
        return resumen_generacion(mix, rng), analisis_generacion(mix, rng, azar)
    if tipo == "demanda":
        demanda = _en_periodo(datos.demanda, rng)
        return resumen_demanda(demanda, rng), analisis_demanda(demanda, rng, azar)
    if tipo == "precio":
        precio = _en_periodo(datos.precio, rng)
        return resumen_precio_bolsa(precio, rng), analisis_precio(precio, rng, azar)
    raise ValueError(f"Tipo de gráfico desconocido: {tipo}")


def ventana_aleatoria(mes: DateRange, azar: random.Random) -> DateRange:
    """Un periodo de entre 7 y 28 días que cae dentro del mes."""
    largo = azar.randint(VENTANA_MIN_DIAS, min(VENTANA_MAX_DIAS, mes.days))
    ultimo_inicio = (mes.end - timedelta(days=largo - 1) - mes.start).days
    inicio = mes.start + timedelta(days=azar.randint(0, ultimo_inicio))
    return DateRange(inicio, inicio + timedelta(days=largo - 1))


def meses_entre(primero: date, ultimo: date) -> list[DateRange]:
    """Meses calendario completos desde `primero` hasta `ultimo` (inclusive)."""
    meses: list[DateRange] = []
    actual = primero
    while actual <= ultimo:
        dias = calendar.monthrange(actual.year, actual.month)[1]
        meses.append(DateRange(actual, actual.replace(day=dias)))
        actual = (actual.replace(day=28) + timedelta(days=4)).replace(day=1)
    return meses


def construir_entrenamiento(
    datos_por_mes: list[DatosMes], azar: random.Random
) -> list[dict[str, Any]]:
    ejemplos: list[dict[str, Any]] = []
    for datos in datos_por_mes:
        for tipo in TIPOS:
            for _ in range(EJEMPLOS_POR_TIPO_Y_MES):
                rng = ventana_aleatoria(datos.rango, azar)
                ejemplos.append(_ejemplo_entrenamiento(tipo, datos, rng, azar))
    return ejemplos


def construir_evaluacion(datos: DatosMes, azar: random.Random) -> list[dict[str, Any]]:
    casos: list[dict[str, Any]] = []
    for tipo in TIPOS:
        for _ in range(CASOS_EVALUACION[tipo]):
            rng = ventana_aleatoria(datos.rango, azar)
            resumen, referencia = construir_ejemplo(tipo, datos, rng, azar)
            casos.append(
                {
                    "tipo": tipo,
                    "periodo": f"{rng.start}/{rng.end}",
                    "messages": mensajes_para(resumen),
                    "resumen": resumen.as_text(),
                    "referencia": referencia,
                }
            )
    return casos


def _ejemplo_entrenamiento(
    tipo: str, datos: DatosMes, rng: DateRange, azar: random.Random
) -> dict[str, Any]:
    resumen, analisis = construir_ejemplo(tipo, datos, rng, azar)
    if cifras_sin_respaldo(
        analisis, resumen
    ):  # no debería pasar: el análisis sale de los mismos datos
        raise RuntimeError(f"Análisis sin respaldo en {tipo} {rng}: {analisis}")
    mensajes = mensajes_para(resumen)
    mensajes.append({"role": "assistant", "content": analisis})
    return {"tipo": tipo, "periodo": f"{rng.start}/{rng.end}", "messages": mensajes}


def _en_periodo(df: pd.DataFrame, rng: DateRange) -> pd.DataFrame:
    inicio = pd.Timestamp(rng.start)
    fin = pd.Timestamp(rng.end) + pd.Timedelta(days=1)
    filtrado: pd.DataFrame = df[(df["timestamp"] >= inicio) & (df["timestamp"] < fin)]
    return filtrado.reset_index(drop=True)


def _cargar_mes(contenedor: Container, mes: DateRange) -> DatosMes:
    return DatosMes(
        rango=mes,
        mix=get_generation_mix(contenedor.xm, mes),
        demanda=get_demand(contenedor.xm, mes),
        precio=get_spot_price(contenedor.xm, mes),
    )


def _escribir(ruta: Path, filas: list[dict[str, Any]]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8") as archivo:
        for fila in filas:
            archivo.write(json.dumps(fila, ensure_ascii=False) + "\n")


def _resumen_conteo(nombre: str, filas: list[dict[str, Any]]) -> str:
    conteo = {tipo: sum(1 for f in filas if f["tipo"] == tipo) for tipo in TIPOS}
    return f"{nombre}: {len(filas)} ejemplos ({conteo})"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Construye el dataset desde datos de XM.")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args(argv)

    contenedor = build_container(load_settings())
    azar = random.Random(SEMILLA)

    meses_train = meses_entre(PRIMER_MES_ENTRENAMIENTO, ULTIMO_MES_ENTRENAMIENTO)
    datos_train = [_cargar_mes(contenedor, mes) for mes in meses_train]
    entrenamiento = construir_entrenamiento(datos_train, azar)
    _escribir(args.salida / "train.jsonl", entrenamiento)
    print(_resumen_conteo("train", entrenamiento))

    datos_eval = _cargar_mes(contenedor, DateRange(MES_EVALUACION, _fin_de_mes(MES_EVALUACION)))
    evaluacion = construir_evaluacion(datos_eval, azar)
    _escribir(args.salida / "eval.jsonl", evaluacion)
    print(_resumen_conteo("eval", evaluacion))


def _fin_de_mes(mes: date) -> date:
    return mes.replace(day=calendar.monthrange(mes.year, mes.month)[1])


if __name__ == "__main__":
    main()
