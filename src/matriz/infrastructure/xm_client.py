"""Cliente de la API pública de XM (https://servapibi.xm.com.co).

Dos endpoints:
- POST /hourly: series horarias. Máximo 31 días por consulta.
- POST /lists: listados (catálogo de recursos).

Usa los certificados del sistema operativo (truststore) en lugar de desactivar la verificación SSL,
porque el servidor de XM no envía su certificado intermedio.
"""

from __future__ import annotations

import logging
import ssl
from typing import Any, Protocol, cast

import pandas as pd
import requests
import truststore
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from matriz.domain.entities import DateRange
from matriz.domain.transform import hourly_records_to_frame, split_range, wide_to_long

log = logging.getLogger(__name__)

BASE_URL = "https://servapibi.xm.com.co"
TIMEOUT_S = 60
MAX_DAYS_PER_REQUEST = 31


class _Poster(Protocol):
    """Lo mínimo que necesita el cliente de una sesión HTTP (permite usar una falsa en pruebas)."""

    def post(self, url: str, *, json: dict[str, Any], timeout: int) -> Any: ...


class XMClient:
    """Implementa XMDataPort usando HTTP directo."""

    def __init__(self, base_url: str = BASE_URL, session: _Poster | None = None) -> None:
        self._base_url = base_url.rstrip("/")
        self._session: _Poster = session if session is not None else _build_session()

    def hourly(self, metric: str, entity: str, rng: DateRange) -> pd.DataFrame:
        partes: list[pd.DataFrame] = []
        for tramo in split_range(rng, MAX_DAYS_PER_REQUEST):
            cuerpo = {
                "MetricId": metric,
                "StartDate": tramo.start.isoformat(),
                "EndDate": tramo.end.isoformat(),
                "Entity": entity,
            }
            log.info("XM hourly %s/%s %s..%s", metric, entity, tramo.start, tramo.end)
            items = self._post("/hourly", cuerpo)
            partes.append(wide_to_long(hourly_records_to_frame(items)))
        if not partes:
            return pd.DataFrame(columns=["timestamp", "code", "value"])
        return pd.concat(partes, ignore_index=True)

    def resources(self) -> pd.DataFrame:
        items = self._post("/lists", {"MetricId": "ListadoRecursos", "Entity": "Sistema"})
        filas = [
            _as_dict(entry.get("Values"))
            for item in items
            for entry in _as_list(item.get("ListEntities"))
        ]
        return pd.DataFrame(filas)

    def _post(self, path: str, cuerpo: dict[str, str]) -> list[dict[str, Any]]:
        url = f"{self._base_url}{path}"
        try:
            respuesta = self._session.post(url, json=cuerpo, timeout=TIMEOUT_S)
            respuesta.raise_for_status()
        except requests.RequestException as exc:
            log.error("Fallo al consultar XM %s: %s", url, exc)
            raise XMUnavailable(f"No se pudo consultar XM ({path}): {exc}") from exc
        datos = respuesta.json()
        return cast(list[dict[str, Any]], datos.get("Items", []))


class XMUnavailable(RuntimeError):
    """La API de XM no respondió o devolvió un error."""


def _build_session() -> _Poster:
    sesion = requests.Session()
    contexto = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    reintentos = Retry(total=3, backoff_factor=1.5, status_forcelist=(500, 502, 503, 504))
    adaptador = _TruststoreAdapter(ssl_context=contexto, max_retries=reintentos)
    sesion.mount("https://", adaptador)
    return sesion


class _TruststoreAdapter(HTTPAdapter):
    """Adaptador HTTPS que usa el contexto SSL de Windows (truststore)."""

    def __init__(self, ssl_context: truststore.SSLContext, **kwargs: Any) -> None:
        self._ssl_context = ssl_context
        super().__init__(**kwargs)

    def init_poolmanager(self, *args: Any, **kwargs: Any) -> None:
        kwargs["ssl_context"] = self._ssl_context
        super().init_poolmanager(*args, **kwargs)


def _as_list(valor: object) -> list[dict[str, Any]]:
    return valor if isinstance(valor, list) else []


def _as_dict(valor: object) -> dict[str, Any]:
    return valor if isinstance(valor, dict) else {}
