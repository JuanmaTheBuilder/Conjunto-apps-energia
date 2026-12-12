from datetime import date

import pandas as pd
import pytest

from matriz.domain.entities import DateRange
from matriz.domain.grounding import cifras_sin_respaldo
from matriz.domain.summary import (
    ChartSummary,
    resumen_demanda,
    resumen_generacion,
    resumen_precio_bolsa,
)

RANGO = DateRange(date(2026, 11, 1), date(2026, 11, 2))


def _mix() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-11-01 00:00", "2026-11-02 00:00"]),
            "fuente": ["Hidráulica", "Térmica gas"],
            "kwh": [3_000_000_000.0, 1_000_000_000.0],  # 3000 GWh + 1000 GWh
        }
    )


def test_resumen_generacion_incluye_las_cifras_clave() -> None:
    texto = resumen_generacion(_mix(), RANGO).as_text()
    assert "Energía generada en el periodo: 4000.0 GWh." in texto
    assert "Participación renovable: 75.0 %." in texto
    assert "Hidráulica: 75.0 %" in texto


def test_resumen_generacion_sin_datos_falla() -> None:
    with pytest.raises(ValueError):
        resumen_generacion(_mix().iloc[0:0], RANGO)


def test_resumen_demanda_calcula_la_diferencia() -> None:
    demanda = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-11-01 18:00", "2026-11-01 19:00"]),
            "comercial": [1_100_000.0, 900_000.0],
            "real": [1_000_000.0, 1_000_000.0],
        }
    )
    texto = resumen_demanda(demanda, RANGO).as_text()
    assert "Demanda comercial total: 2.0 GWh." in texto
    assert "+0.0 %" in texto  # 2.0 frente a 2.0 GWh


def test_resumen_precio_incluye_maximo_y_minimo() -> None:
    precio = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-11-01 03:00", "2026-11-01 19:00"]),
            "precio": [200.0, 850.0],
        }
    )
    texto = resumen_precio_bolsa(precio, RANGO).as_text()
    assert "Precio máximo: 850 COP/kWh a las 2026-11-01 19:00." in texto
    assert "Precio mínimo: 200 COP/kWh a las 2026-11-01 03:00." in texto


def test_el_resumen_no_contiene_datos_crudos_sino_lineas_cortas() -> None:
    resumen = resumen_generacion(_mix(), RANGO)
    assert isinstance(resumen, ChartSummary)
    assert len(resumen.lineas) <= 15


# --- Comprobación de cifras (grounding) ---------------------------------------------------


def _resumen() -> ChartSummary:
    return ChartSummary("Demo", ("Energía total: 7569.4 GWh.", "Participación renovable: 61.3 %."))


def test_cifras_del_resumen_quedan_respaldadas() -> None:
    assert cifras_sin_respaldo("Se generaron 7569.4 GWh, el 61.3 % renovable.", _resumen()) == []


def test_redondeo_razonable_queda_respaldado() -> None:
    assert cifras_sin_respaldo("Cerca de 7569 GWh, el 61 % del total.", _resumen()) == []


def test_formato_colombiano_queda_respaldado() -> None:
    assert cifras_sin_respaldo("Se generaron 7.569,4 GWh.", _resumen()) == []


def test_cifra_inventada_se_marca() -> None:
    sin = cifras_sin_respaldo("Se generaron 9000 GWh.", _resumen())
    assert sin == ["9000"]


def test_fechas_y_horas_no_cuentan_como_cifras() -> None:
    assert cifras_sin_respaldo("El pico fue el 2026-11-01 a las 19:00.", _resumen()) == []


def test_un_analisis_sin_cifras_no_tiene_problemas() -> None:
    assert cifras_sin_respaldo("La generación fue alta y mayormente limpia.", _resumen()) == []
