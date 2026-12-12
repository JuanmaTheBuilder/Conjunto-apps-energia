"""Descarga un mes de datos de XM y muestra tablas limpias.

Uso:
    python scripts/descargar.py 2026-11

La primera vez consulta XM y guarda en data/cache/. Las siguientes salen del disco.
"""

from __future__ import annotations

import argparse
import calendar
from datetime import date

import pandas as pd

from matriz.application.get_demand import get_demand
from matriz.application.get_generation_mix import get_generation_mix
from matriz.application.get_spot_price import get_spot_price
from matriz.composition import build_container
from matriz.config import load_settings
from matriz.domain.entities import DateRange


def _rango_del_mes(texto: str) -> DateRange:
    anio, mes = (int(p) for p in texto.split("-"))
    ultimo = calendar.monthrange(anio, mes)[1]
    return DateRange(date(anio, mes, 1), date(anio, mes, ultimo))


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga un mes de datos de XM.")
    parser.add_argument("mes", help="Mes en formato AAAA-MM, p. ej. 2026-11")
    args = parser.parse_args()

    rng = _rango_del_mes(args.mes)
    contenedor = build_container(load_settings())

    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", None)
    print(f"\n== Generación por fuente (kWh por día), {args.mes}")
    mix = get_generation_mix(contenedor.xm, rng)
    print(mix.groupby([mix["timestamp"].dt.date, "fuente"])["kwh"].sum().unstack().round(0).head(5))

    print(f"\n== Demanda (kWh por hora), primeras filas, {args.mes}")
    print(get_demand(contenedor.xm, rng).head(5))

    print(f"\n== Precio de bolsa (COP/kWh), primeras filas, {args.mes}")
    print(get_spot_price(contenedor.xm, rng).head(5))


if __name__ == "__main__":
    main()
