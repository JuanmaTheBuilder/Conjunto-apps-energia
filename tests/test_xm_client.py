import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
import requests

from matriz.domain.entities import DateRange
from matriz.domain.errors import XMUnavailable
from matriz.infrastructure.xm_client import XMClient

FIXTURES = Path(__file__).parent / "fixtures"


class _Respuesta:
    def __init__(self, datos: dict[str, Any], status: int = 200) -> None:
        self._datos = datos
        self._status = status

    def raise_for_status(self) -> None:
        if self._status >= 400:
            raise requests.HTTPError(f"HTTP {self._status}")

    def json(self) -> dict[str, Any]:
        return self._datos


class _SesionFalsa:
    def __init__(self, respuesta: _Respuesta | Exception) -> None:
        self._respuesta = respuesta
        self.cuerpos: list[dict[str, Any]] = []

    def post(self, url: str, json: dict[str, Any], timeout: int) -> _Respuesta:
        self.cuerpos.append(json)
        if isinstance(self._respuesta, Exception):
            raise self._respuesta
        return self._respuesta


def _gene() -> dict[str, Any]:
    datos: dict[str, Any] = json.loads((FIXTURES / "gene_recorte.json").read_text(encoding="utf-8"))
    return datos


def test_hourly_envia_el_cuerpo_que_espera_la_api() -> None:
    sesion = _SesionFalsa(_Respuesta(_gene()))
    XMClient(session=sesion).hourly(
        "Gene", "Recurso", DateRange(date(2026, 11, 1), date(2026, 11, 1))
    )
    assert sesion.cuerpos == [
        {
            "MetricId": "Gene",
            "StartDate": "2026-11-01",
            "EndDate": "2026-11-01",
            "Entity": "Recurso",
        }
    ]


def test_hourly_parte_rangos_largos_en_varias_consultas() -> None:
    sesion = _SesionFalsa(_Respuesta(_gene()))
    XMClient(session=sesion).hourly(
        "Gene", "Recurso", DateRange(date(2026, 1, 1), date(2026, 3, 31))
    )
    assert len(sesion.cuerpos) == 3  # 31 + 28 + 31 días


def test_hourly_devuelve_formato_largo() -> None:
    sesion = _SesionFalsa(_Respuesta(_gene()))
    datos = XMClient(session=sesion).hourly(
        "Gene", "Recurso", DateRange(date(2026, 11, 1), date(2026, 11, 1))
    )
    assert list(datos.columns) == ["timestamp", "code", "value"]
    assert len(datos) == 3 * 24


def test_error_de_red_se_convierte_en_xm_unavailable() -> None:
    sesion = _SesionFalsa(requests.ConnectionError("sin red"))
    with pytest.raises(XMUnavailable):
        XMClient(session=sesion).hourly(
            "Gene", "Recurso", DateRange(date(2026, 1, 1), date(2026, 1, 2))
        )


def test_error_http_se_convierte_en_xm_unavailable() -> None:
    sesion = _SesionFalsa(_Respuesta({}, status=503))
    with pytest.raises(XMUnavailable):
        XMClient(session=sesion).resources()


@pytest.mark.network
def test_api_real_de_xm_responde() -> None:
    """Prueba de humo contra XM real. No se corre por defecto: `pytest -m network`."""
    datos = XMClient().hourly(
        "PrecBolsNaci", "Sistema", DateRange(date(2026, 11, 1), date(2026, 11, 1))
    )
    assert len(datos) == 24
