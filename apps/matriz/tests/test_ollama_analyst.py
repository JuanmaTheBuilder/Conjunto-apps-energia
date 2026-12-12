from typing import Any

import pytest
import requests

from matriz.domain.errors import AnalystUnavailable
from matriz.domain.prompts import SYSTEM_PROMPT, mensajes_para
from matriz.domain.summary import ChartSummary
from matriz.infrastructure.null_analyst import NullAnalyst
from matriz.infrastructure.ollama_analyst import OllamaAnalyst


class _Respuesta:
    def __init__(self, datos: dict[str, Any] | None = None, status: int = 200) -> None:
        self._datos = datos or {}
        self.status_code = status
        self.text = "error"

    def json(self) -> dict[str, Any]:
        return self._datos


class _Sesion:
    def __init__(self, respuesta: _Respuesta | Exception) -> None:
        self._respuesta = respuesta
        self.cuerpos: list[dict[str, Any]] = []
        self.urls: list[str] = []

    def post(self, url: str, *, json: dict[str, Any], timeout: int) -> _Respuesta:
        self.urls.append(url)
        self.cuerpos.append(json)
        if isinstance(self._respuesta, Exception):
            raise self._respuesta
        return self._respuesta


RESUMEN = ChartSummary("Demo", ("Energía total: 7569.4 GWh.",))


def test_envia_el_prompt_y_pide_respuesta_completa() -> None:
    sesion = _Sesion(_Respuesta({"message": {"content": "Texto del análisis."}}))
    OllamaAnalyst("qwen2.5:0.5b", session=sesion).analyze(RESUMEN)

    cuerpo = sesion.cuerpos[0]
    assert cuerpo["model"] == "qwen2.5:0.5b"
    assert cuerpo["stream"] is False
    assert cuerpo["messages"][0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert cuerpo["messages"] == mensajes_para(RESUMEN)
    assert sesion.urls[0].endswith("/api/chat")


def test_devuelve_el_texto_sin_espacios_sobrantes() -> None:
    sesion = _Sesion(_Respuesta({"message": {"content": "  Listo.  \n"}}))
    assert OllamaAnalyst("m", session=sesion).analyze(RESUMEN) == "Listo."


def test_ollama_apagado_se_convierte_en_analyst_unavailable() -> None:
    sesion = _Sesion(requests.ConnectionError("conexión rechazada"))
    with pytest.raises(AnalystUnavailable, match="Ollama"):
        OllamaAnalyst("m", session=sesion).analyze(RESUMEN)


def test_modelo_no_instalado_da_un_mensaje_claro() -> None:
    sesion = _Sesion(_Respuesta(status=404))
    with pytest.raises(AnalystUnavailable, match="no está instalado"):
        OllamaAnalyst("matriz-analista", session=sesion).analyze(RESUMEN)


def test_respuesta_vacia_se_trata_como_error() -> None:
    sesion = _Sesion(_Respuesta({"message": {"content": "   "}}))
    with pytest.raises(AnalystUnavailable, match="vacío"):
        OllamaAnalyst("m", session=sesion).analyze(RESUMEN)


def test_analista_nulo_siempre_avisa() -> None:
    with pytest.raises(AnalystUnavailable, match="desactivada"):
        NullAnalyst().analyze(RESUMEN)
