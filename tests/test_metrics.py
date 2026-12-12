from datetime import datetime

import pandas as pd
import pytest

from matriz.domain.metrics import (
    fuente_dominante,
    hora_de_maximo,
    participacion_por_fuente,
    perfil_horario,
    porcentaje_renovable,
    resumen_precio,
    total,
    totales_diarios,
)


def _mix() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2026-01-01 00:00", "2026-01-01 00:00", "2026-01-01 01:00"]
            ),
            "fuente": ["Hidráulica", "Térmica gas", "Hidráulica"],
            "kwh": [60.0, 40.0, 100.0],
        }
    )


def test_total_suma_la_columna() -> None:
    assert total(_mix(), "kwh") == pytest.approx(200.0)


def test_total_de_tabla_vacia_es_cero() -> None:
    assert total(_mix().iloc[0:0], "kwh") == 0.0


def test_participacion_suma_cien_por_ciento_y_ordena() -> None:
    p = participacion_por_fuente(_mix())
    assert list(p["fuente"]) == ["Hidráulica", "Térmica gas"]
    assert p["porcentaje"].sum() == pytest.approx(100.0)
    assert p.loc[0, "porcentaje"] == pytest.approx(80.0)


def test_porcentaje_renovable_solo_cuenta_fuentes_renovables() -> None:
    assert porcentaje_renovable(_mix()) == pytest.approx(80.0)


def test_porcentaje_renovable_sin_datos_es_cero() -> None:
    assert porcentaje_renovable(_mix().iloc[0:0]) == 0.0


def test_fuente_dominante() -> None:
    assert fuente_dominante(_mix()) == "Hidráulica"
    assert fuente_dominante(_mix().iloc[0:0]) is None


def test_totales_diarios_agrupa_por_dia() -> None:
    mix = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2026-01-01 05:00", "2026-01-01 06:00", "2026-01-02 05:00"]
            ),
            "kwh": [1.0, 2.0, 4.0],
        }
    )
    diario = totales_diarios(mix, "kwh")
    assert list(diario["kwh"]) == [3.0, 4.0]


def test_perfil_horario_promedia_por_hora_del_dia() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2026-01-01 08:00", "2026-01-02 08:00", "2026-01-02 09:00"]
            ),
            "precio": [100.0, 300.0, 50.0],
        }
    )
    perfil = perfil_horario(df, "precio")
    assert list(perfil["hora"]) == [8, 9]
    assert perfil.loc[0, "precio"] == pytest.approx(200.0)


def test_hora_de_maximo() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-01-01 10:00", "2026-01-01 19:00"]),
            "precio": [5.0, 9.0],
        }
    )
    assert hora_de_maximo(df, "precio") == datetime(2026, 1, 1, 19, 0)


def test_resumen_precio() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2026-01-01 03:00", "2026-01-01 19:00", "2026-01-01 12:00"]
            ),
            "precio": [200.0, 850.0, 400.0],
        }
    )
    r = resumen_precio(df)
    assert r.promedio == pytest.approx((200 + 850 + 400) / 3)
    assert r.minimo == 200.0
    assert r.hora_minimo == datetime(2026, 1, 1, 3, 0)
    assert r.maximo == 850.0
    assert r.hora_maximo == datetime(2026, 1, 1, 19, 0)


def test_resumen_precio_sin_datos_falla() -> None:
    with pytest.raises(ValueError):
        resumen_precio(pd.DataFrame({"timestamp": [], "precio": []}))
