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
from matriz.domain.ports import XMDataPort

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


def _parchear(monkeypatch: pytest.MonkeyPatch, xm: XMDataPort) -> None:
    """Sustituye el contenedor real por uno falso y vacía la caché de Streamlit.

    La caché es necesaria: sin ella, una prueba podría recibir datos de la anterior.
    """
    st.cache_data.clear()
    monkeypatch.setattr("matriz.ui.data.get_container", lambda: Container(xm=xm))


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
