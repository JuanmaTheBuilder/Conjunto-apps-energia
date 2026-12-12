"""Configuración de la app, leída de variables de entorno (archivo .env)."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Valores de configuración que cambian entre equipos o entre modelos."""

    analyst_backend: str
    analyst_model: str
    ollama_url: str
    cache_dir: Path


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Construye la configuración.

    Si no se pasa `env`, se carga el archivo `.env` (si existe) y se usa el entorno real.
    Pasar `env` explícito sirve para las pruebas.
    """
    if env is None:
        load_dotenv()
        env = os.environ

    return Settings(
        analyst_backend=env.get("ANALYST_BACKEND", "null"),
        analyst_model=env.get("ANALYST_MODEL", "qwen2.5:0.5b"),
        ollama_url=env.get("OLLAMA_URL", "http://localhost:11434"),
        cache_dir=Path(env.get("CACHE_DIR", "data/cache")),
    )
