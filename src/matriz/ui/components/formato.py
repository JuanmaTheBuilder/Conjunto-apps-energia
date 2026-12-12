"""Formato de números al estilo colombiano: 1.234,5 (punto para miles, coma para decimales)."""

from __future__ import annotations

from datetime import datetime


def numero(valor: float, decimales: int = 0) -> str:
    texto = f"{valor:,.{decimales}f}"  # 1,234.5 (formato inglés)
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def gwh_desde_kwh(kwh: float) -> str:
    return f"{numero(kwh / 1_000_000, 1)} GWh"


def cop_kwh(valor: float) -> str:
    return f"{numero(valor, 0)} COP/kWh"


def hora(momento: datetime) -> str:
    return f"{momento:%d/%m} {momento.hour:02d}:00"
