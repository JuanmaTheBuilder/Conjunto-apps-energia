"""Analista con Ollama: redacta el análisis con un modelo local (por defecto en localhost:11434)."""

from __future__ import annotations

import logging
from typing import Any, Protocol

import requests

from matriz.domain.errors import AnalystUnavailable
from matriz.domain.prompts import mensajes_para
from matriz.domain.summary import ChartSummary

log = logging.getLogger(__name__)

TIMEOUT_S = 120
TEMPERATURA = 0.2
MAX_TOKENS = 220


class _Poster(Protocol):
    def post(self, url: str, *, json: dict[str, Any], timeout: int) -> Any: ...


class OllamaAnalyst:
    """Implementa AnalystPort usando la API de chat de Ollama."""

    def __init__(
        self,
        modelo: str,
        base_url: str = "http://localhost:11434",
        session: _Poster | None = None,
    ) -> None:
        self._modelo = modelo
        self._url = f"{base_url.rstrip('/')}/api/chat"
        self._session: _Poster = session if session is not None else requests.Session()

    def analyze(self, resumen: ChartSummary) -> str:
        return self.chat(mensajes_para(resumen))

    def chat(self, mensajes: list[dict[str, str]]) -> str:
        """Envía mensajes ya construidos (sistema + usuario) y devuelve el texto del modelo."""
        cuerpo = {
            "model": self._modelo,
            "messages": mensajes,
            "stream": False,
            "options": {"temperature": TEMPERATURA, "num_predict": MAX_TOKENS},
        }
        try:
            respuesta = self._session.post(self._url, json=cuerpo, timeout=TIMEOUT_S)
        except requests.RequestException as exc:
            log.error("No se pudo conectar con Ollama en %s: %s", self._url, exc)
            raise AnalystUnavailable(
                "no se pudo conectar con Ollama. ¿Está abierto Ollama?"
            ) from exc

        if respuesta.status_code == 404:
            raise AnalystUnavailable(f"el modelo '{self._modelo}' no está instalado en Ollama.")
        if respuesta.status_code >= 400:
            log.error("Ollama respondió %s: %s", respuesta.status_code, respuesta.text)
            raise AnalystUnavailable(f"Ollama devolvió un error (HTTP {respuesta.status_code}).")

        contenido = respuesta.json().get("message", {}).get("content", "")
        if not isinstance(contenido, str) or not contenido.strip():
            raise AnalystUnavailable("el modelo respondió vacío.")
        return contenido.strip()
