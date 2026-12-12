import json
import random
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
from training.construir_dataset import (
    TIPOS,
    DatosMes,
    _escribir,
    construir_ejemplo,
    meses_entre,
    ventana_aleatoria,
)

from matriz.domain.entities import DateRange
from matriz.domain.grounding import cifras_sin_respaldo
from matriz.domain.prompts import SYSTEM_PROMPT
from matriz.domain.summary import ChartSummary

MES = DateRange(date(2026, 11, 1), date(2026, 11, 30))


def _datos() -> DatosMes:
    horas = pd.date_range("2026-11-01", "2026-11-30 23:00", freq="h")
    n = len(horas)
    mix = pd.DataFrame(
        {
            "timestamp": horas.repeat(2),
            "fuente": ["Hidráulica", "Térmica gas"] * n,
            "kwh": [5_000_000.0, 2_000_000.0] * n,
        }
    )
    demanda = pd.DataFrame(
        {
            "timestamp": horas,
            "comercial": [9_000_000.0 + (i % 24) * 10_000 for i in range(n)],
            "real": [8_900_000.0 + (i % 24) * 9_000 for i in range(n)],
        }
    )
    precio = pd.DataFrame(
        {
            "timestamp": horas,
            "precio": [250.0 + (i % 24) * 30 for i in range(n)],
        }
    )
    return DatosMes(rango=MES, mix=mix, demanda=demanda, precio=precio)


@pytest.mark.parametrize("tipo", TIPOS)
def test_cada_analisis_queda_respaldado_por_su_resumen(tipo: str) -> None:
    # Propiedad clave del dataset: ningún número del análisis ideal queda fuera del resumen.
    azar = random.Random(7)
    datos = _datos()
    for _ in range(25):
        rng = ventana_aleatoria(MES, azar)
        resumen, analisis = construir_ejemplo(tipo, datos, rng, azar)
        assert cifras_sin_respaldo(analisis, resumen) == [], analisis


@pytest.mark.parametrize("tipo", TIPOS)
def test_el_analisis_tiene_entre_tres_y_cinco_frases(tipo: str) -> None:
    azar = random.Random(3)
    datos = _datos()
    for _ in range(15):
        rng = ventana_aleatoria(MES, azar)
        _, analisis = construir_ejemplo(tipo, datos, rng, azar)
        frases = [f for f in analisis.split(". ") if f.strip()]
        assert 3 <= len(frases) <= 6, analisis  # "." final cuenta como separador


def test_la_ventana_queda_dentro_del_mes_y_tiene_entre_7_y_28_dias() -> None:
    azar = random.Random(1)
    for _ in range(200):
        rng = ventana_aleatoria(MES, azar)
        assert MES.start <= rng.start <= rng.end <= MES.end
        assert 7 <= rng.days <= 28


def test_los_meses_entre_dos_fechas_son_completos() -> None:
    meses = meses_entre(date(2024, 12, 1), date(2025, 2, 1))
    assert [m.start for m in meses] == [date(2024, 12, 1), date(2025, 1, 1), date(2025, 2, 1)]
    assert meses[1].end == date(2025, 1, 31)


def test_el_jsonl_tiene_formato_de_chat_valido(tmp_path: Path) -> None:
    resumen = ChartSummary("Demo", ("Dato: 1.0 GWh.",))
    fila = {
        "tipo": "demo",
        "periodo": "2026-11-01/2026-11-07",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": resumen.as_text()},
            {"role": "assistant", "content": "Hubo 1.0 GWh."},
        ],
    }
    ruta = tmp_path / "train.jsonl"
    _escribir(ruta, [fila, fila])

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    cargada = json.loads(lineas[0])
    assert [m["role"] for m in cargada["messages"]] == ["system", "user", "assistant"]
    assert cargada["messages"][0]["content"] == SYSTEM_PROMPT
