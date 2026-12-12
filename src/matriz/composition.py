"""Composition root: único módulo autorizado a importar `infrastructure`.

Conecta los puertos del dominio con sus adaptadores concretos. Así, el resto del código
nunca sabe si los datos vienen de XM por red o de la caché en disco.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from matriz.config import Settings
from matriz.domain.ports import XMDataPort
from matriz.infrastructure.parquet_cache import CachedXMData
from matriz.infrastructure.xm_client import XMClient


@dataclass(frozen=True)
class Container:
    """Dependencias ya cableadas que usan las páginas y los scripts."""

    xm: XMDataPort


def build_container(settings: Settings, xm: XMDataPort | None = None) -> Container:
    """Arma el contenedor. Si se pasa `xm` (p. ej. un falso en pruebas), no se usa la red."""
    if xm is None:
        xm = CachedXMData(origen=XMClient(), carpeta=Path(settings.cache_dir))
    return Container(xm=xm)
