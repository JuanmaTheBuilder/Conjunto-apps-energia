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
    # False cuando no hay modelo configurado (backend "null"): la UI oculta el botón de IA.
    ia_activada: bool = True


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
    return Container(xm=xm, analyst=analyst, ia_activada=ia_configurada(settings))


def ia_configurada(settings: Settings) -> bool:
    """True si hay un modelo de IA configurado (hoy solo Ollama)."""
    return settings.analyst_backend == "ollama"


def build_analyst(settings: Settings) -> AnalystPort:
    if ia_configurada(settings):
        return OllamaAnalyst(modelo=settings.analyst_model, base_url=settings.ollama_url)
    return NullAnalyst()
