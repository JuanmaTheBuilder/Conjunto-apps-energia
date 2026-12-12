"""Prueba de la app completa con Streamlit AppTest. Usa datos falsos: no hay red."""

from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from fake_xm import FakeXM
from matriz.composition import Container
from matriz.domain.entities import (
    ENTITY_RECURSO,
    ENTITY_SISTEMA,
    METRIC_DEMANDA_COMERCIAL,
    METRIC_DEMANDA_REAL,
    METRIC_GENERACION,
    METRIC_PRECIO_BOLSA,
)
from matriz.domain.errors import XMUnavailable
from matriz.domain.ports import AnalystPort, XMDataPort
from matriz.domain.summary import ChartSummary

APP = Path(__file__).parent.parent / "src" / "matriz" / "ui" / "app.py"


class _XMCaido:
    def hourly(self, metric: str, entity: str, rng: object) -> pd.DataFrame:
        raise XMUnavailable("servidor caído (prueba)")

    def resources(self) -> pd.DataFrame:
        raise XMUnavailable("servidor caído (prueba)")


def _xm_falso() -> FakeXM:
    return FakeXM(
        series={
            (METRIC_GENERACION, ENTITY_RECURSO): [("HID1", 100.0), ("TER1", 40.0)],
            (METRIC_DEMANDA_COMERCIAL, ENTITY_SISTEMA): [("Sistema", 900.0)],
            (METRIC_DEMANDA_REAL, ENTITY_SISTEMA): [("Sistema", 950.0)],
            (METRIC_PRECIO_BOLSA, ENTITY_SISTEMA): [("Sistema", 300.0)],
        },
        recursos=pd.DataFrame({"Code": ["HID1", "TER1"], "EnerSource": ["AGUA", "GAS"]}),
    )


class _AnalistaFalso:
    """Devuelve un análisis fijo: la prueba comprueba que la app lo muestra."""

    def analyze(self, resumen: ChartSummary) -> str:
        return "La generación fue alta. Hay 7569.4 GWh y 99999 kWh de más."


def _analista() -> AnalystPort:
    return _AnalistaFalso()


def _parchear(monkeypatch: pytest.MonkeyPatch, xm: XMDataPort, ia_activada: bool = True) -> None:
    """Sustituye el contenedor real por uno falso y vacía la caché de Streamlit.

    La caché es necesaria: sin ella, una prueba podría recibir datos de la anterior.
    """
    st.cache_data.clear()
    monkeypatch.setattr(
        "matriz.ui.data.get_container",
        lambda: Container(xm=xm, analyst=_analista(), ia_activada=ia_activada),
    )


def _app() -> AppTest:
    return AppTest.from_file(str(APP), default_timeout=60)


def test_la_app_arranca_con_datos_falsos(monkeypatch: pytest.MonkeyPatch) -> None:
    _parchear(monkeypatch, _xm_falso())
    at = _app().run()
    assert not at.exception
    assert len(at.metric) == 3  # KPI de la página de generación
    assert len(at.get("plotly_chart")) == 2  # área y dona


def test_muestra_el_error_si_xm_no_responde(monkeypatch: pytest.MonkeyPatch) -> None:
    _parchear(monkeypatch, _XMCaido())
    at = _app().run()
    assert not at.exception
    assert len(at.error) == 1
    assert "servidor caído" in at.error[0].value


def test_el_boton_analizar_muestra_el_texto_y_avisa_cifras_sin_respaldo(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _parchear(monkeypatch, _xm_falso())
    at = _app().run()
    boton = [b for b in at.button if b.label == "Analizar con IA"]
    assert len(boton) == 1
    boton[0].click().run()
    assert not at.exception
    textos = [m.value for m in at.markdown]
    assert any("La generación fue alta" in t for t in textos)
    assert any("99999" in w.value for w in at.warning)  # cifra que no está en el resumen


def test_sin_ia_configurada_no_hay_boton_analizar(monkeypatch: pytest.MonkeyPatch) -> None:
    _parchear(monkeypatch, _xm_falso(), ia_activada=False)
    at = _app().run()
    assert not at.exception
    assert not [b for b in at.button if b.label == "Analizar con IA"]


@pytest.mark.parametrize(
    ("pagina", "graficos_esperados"),
    [("pages/demanda.py", 1), ("pages/precio.py", 2)],
)
def test_las_demas_paginas_renderizan(
    monkeypatch: pytest.MonkeyPatch, pagina: str, graficos_esperados: int
) -> None:
    _parchear(monkeypatch, _xm_falso())
    at = _app().run()
    at.switch_page(pagina).run()
    assert not at.exception
    assert len(at.get("plotly_chart")) == graficos_esperados
