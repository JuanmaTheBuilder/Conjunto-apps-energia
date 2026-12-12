from datetime import date

import pandas as pd

from fake_xm import FakeXM
from matriz.application.get_demand import get_demand
from matriz.application.get_generation_mix import get_generation_mix
from matriz.application.get_spot_price import get_spot_price
from matriz.domain.entities import (
    ENTITY_RECURSO,
    ENTITY_SISTEMA,
    METRIC_DEMANDA_COMERCIAL,
    METRIC_DEMANDA_REAL,
    METRIC_GENERACION,
    METRIC_PRECIO_BOLSA,
    DateRange,
)

UN_DIA = DateRange(date(2026, 11, 1), date(2026, 11, 1))


def _xm_de_prueba() -> FakeXM:
    return FakeXM(
        series={
            (METRIC_GENERACION, ENTITY_RECURSO): [("HID1", 100.0), ("SOL1", 50.0), ("RARA", 7.0)],
            (METRIC_DEMANDA_COMERCIAL, ENTITY_SISTEMA): [("Sistema", 900.0)],
            (METRIC_DEMANDA_REAL, ENTITY_SISTEMA): [("Sistema", 950.0)],
            (METRIC_PRECIO_BOLSA, ENTITY_SISTEMA): [("Sistema", 300.0)],
        },
        recursos=pd.DataFrame(
            {
                "Code": ["HID1", "SOL1"],
                "EnerSource": ["AGUA", "RAD SOLAR"],
            }
        ),
    )


def test_generacion_suma_por_fuente_y_hora() -> None:
    mix = get_generation_mix(_xm_de_prueba(), UN_DIA)
    primera_hora = mix[mix["timestamp"] == pd.Timestamp("2026-11-01 00:00")]
    kwh = dict(zip(primera_hora["fuente"], primera_hora["kwh"], strict=True))
    assert kwh == {"Hidráulica": 100.0, "Solar": 50.0, "Otras": 7.0}


def test_generacion_planta_sin_catalogo_va_a_otras() -> None:
    mix = get_generation_mix(_xm_de_prueba(), UN_DIA)
    assert set(mix.loc[mix["fuente"] == "Otras", "kwh"]) == {7.0}


def test_generacion_tiene_una_fila_por_hora_y_fuente() -> None:
    mix = get_generation_mix(_xm_de_prueba(), UN_DIA)
    assert len(mix) == 24 * 3


def test_demanda_une_comercial_y_real_por_hora() -> None:
    demanda = get_demand(_xm_de_prueba(), UN_DIA)
    assert list(demanda.columns) == ["timestamp", "comercial", "real"]
    assert len(demanda) == 24
    assert demanda.iloc[0]["comercial"] == 900.0
    assert demanda.iloc[0]["real"] == 950.0


def test_precio_devuelve_timestamp_y_precio() -> None:
    precio = get_spot_price(_xm_de_prueba(), UN_DIA)
    assert list(precio.columns) == ["timestamp", "precio"]
    assert (precio["precio"] == 300.0).all()
