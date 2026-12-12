"""Comprobación de fidelidad: ¿el análisis solo cita cifras que están en el resumen?

Es una comprobación simple, no una prueba perfecta:
- Ignora fechas y horas (2026-11-10, 18:00), porque son etiquetas y no cifras.
- Acepta redondeos: si el resumen dice 61.3 y el análisis dice 61, cuenta como respaldada.
- Un número con separador de miles ambiguo (p. ej. "7.569") se marca para revisión.
"""

from __future__ import annotations

import re

from matriz.domain.summary import ChartSummary

_FECHA_HORA = re.compile(r"\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}|\d{1,2}/\d{1,2}(?:/\d{2,4})?")
_NUMERO = re.compile(r"\d+(?:[.,]\d+)*")


def cifras_sin_respaldo(analisis: str, resumen: ChartSummary) -> list[str]:
    """Devuelve las cifras del análisis que no aparecen en el resumen (tal como se escribieron)."""
    return cifras_sin_respaldo_texto(analisis, resumen.as_text())


def cifras_sin_respaldo_texto(analisis: str, resumen_texto: str) -> list[str]:
    """Igual que `cifras_sin_respaldo`, pero recibe el texto del resumen (p. ej. del dataset)."""
    permitidas = [_valor(t) for t in _cifras(resumen_texto)]
    sin_respaldo: list[str] = []
    for token in _cifras(analisis):
        valor = _valor(token)
        if not any(_coincide(token, valor, p) for p in permitidas):
            sin_respaldo.append(token)
    return sin_respaldo


def _cifras(texto: str) -> list[str]:
    limpio = _FECHA_HORA.sub(" ", texto)
    return _NUMERO.findall(limpio)


def _valor(token: str) -> float:
    if "," in token and "." in token:  # 7.569,4 (formato colombiano)
        normal = token.replace(".", "").replace(",", ".")
    elif "," in token:  # 61,3
        normal = token.replace(",", ".")
    elif token.count(".") > 1:  # 7.569.000
        normal = token.replace(".", "")
    else:  # 61.3 o 7569
        normal = token
    return float(normal)


def _decimales(token: str) -> int:
    if "," in token:
        return len(token.split(",")[-1])
    if token.count(".") == 1:
        return len(token.split(".")[-1])
    return 0


def _coincide(token: str, valor: float, permitido: float) -> bool:
    tolerancia: float = 0.5 * 10 ** (-_decimales(token))
    coincide: bool = abs(valor - permitido) <= tolerancia + 1e-9
    return coincide
