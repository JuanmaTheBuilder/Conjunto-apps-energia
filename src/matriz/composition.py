"""Composition root: único módulo autorizado a importar `infrastructure`.

Conecta los puertos del dominio con sus adaptadores concretos. Así, el resto del código
nunca sabe si los datos vienen de XM por red o de la caché, ni si el análisis lo escribe
Ollama o no escribe nada.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from matriz.config import Settings
from matriz.domain.ports import AnalystPort, XMDataPort
from matriz.infrastructure.null_analyst import NullAnalyst
from matriz.infrastructure.ollama_analyst import OllamaAnalyst
from matriz.infrastructure.parquet_cache import CachedXMData
from matriz.infrastructure.xm_client import XMClient


@dataclass(frozen=True)
class Container:
    """Dependencias ya cableadas que usan las páginas y los scripts."""

    xm: XMDataPort
    analyst: AnalystPort


def build_container(
    settings: Settings,
    xm: XMDataPort | None = None,
    analyst: AnalystPort | None = None,
) -> Container:
    """Arma el contenedor. Los puertos se pueden pasar (p. ej. falsos en las pruebas)."""
    if xm is None:
        xm = CachedXMData(origen=XMClient(), carpeta=Path(settings.cache_dir))
    if analyst is None:
        analyst = build_analyst(settings)
    return Container(xm=xm, analyst=analyst)


def build_analyst(settings: Settings) -> AnalystPort:
    if settings.analyst_backend == "ollama":
        return OllamaAnalyst(modelo=settings.analyst_model, base_url=settings.ollama_url)
    return NullAnalyst()
