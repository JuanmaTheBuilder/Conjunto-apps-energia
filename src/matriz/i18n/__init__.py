"""Textos de la interfaz. Ninguna cadena visible se escribe directamente en los componentes."""

from __future__ import annotations

import json
from functools import cache
from importlib import resources


@cache
def _load(lang: str) -> dict[str, str]:
    text = resources.files("matriz").joinpath(f"i18n/{lang}.json").read_text(encoding="utf-8")
    data: dict[str, str] = json.loads(text)
    return data


def t(key: str, lang: str = "es", **params: object) -> str:
    """Devuelve el texto de `key`. Falla con KeyError si no existe (así se detectan olvidos)."""
    return _load(lang)[key].format(**params)
