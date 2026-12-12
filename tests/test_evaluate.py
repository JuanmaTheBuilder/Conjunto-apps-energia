"""Pruebas de las métricas de evaluación con un analista falso (sin Ollama)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from training.evaluate import (
    cifra_principal,
    contar_frases,
    escribir_informe,
    evaluar_caso,
    resumir,
)

from matriz.domain.errors import AnalystUnavailable

RESUMEN = (
    "Generación por fuente\n- Energía generada en el periodo: 6286.5 GWh.\n- Hidráulica: 52.5 %."
)
CASO: dict[str, Any] = {
    "tipo": "generacion",
    "periodo": "2026-11-06/2026-11-30",
    "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}],
    "resumen": RESUMEN,
    "referencia": "Durante 25 días se generaron 6286.5 GWh el 2026-11-27.",
}


class _Falso:
    def __init__(self, respuesta: str | Exception) -> None:
        self._respuesta = respuesta

    def chat(self, mensajes: list[dict[str, str]]) -> str:
        if isinstance(self._respuesta, Exception):
            raise self._respuesta
        return self._respuesta


def test_cifra_principal_es_la_primera_con_unidad() -> None:
    # Los días no cuentan: el dato principal es el que lleva unidad.
    assert cifra_principal("En 11 días el sistema generó 2791.6 GWh el 2026-11-27.") == "2791.6"


def test_cifra_principal_acepta_precios_en_cop() -> None:
    assert cifra_principal("El precio promedio fue 769 COP/kWh.") == "769"


def test_cifra_principal_vacia_si_no_hay_cifras() -> None:
    assert cifra_principal("Sin cifras.") == ""


def test_contar_frases() -> None:
    assert contar_frases("Uno. Dos! ¿Tres? Cuatro.") == 4
    assert contar_frases("Valor 7.569,4 GWh y 61.3 %. Fin.") == 2


def test_evaluar_caso_buena_respuesta() -> None:
    texto = "Se generaron 6286.5 GWh. La hidráulica aportó 52.5 %. Fue un periodo estable."
    resultado = evaluar_caso(_Falso(texto), "modelo", CASO)
    assert resultado.error is None
    assert resultado.sin_respaldo == ()
    assert resultado.menciona_principal is True
    assert resultado.frases == 3


def test_evaluar_caso_detecta_cifra_inventada() -> None:
    resultado = evaluar_caso(_Falso("Se generaron 9999 GWh."), "modelo", CASO)
    assert resultado.sin_respaldo == ("9999",)
    assert resultado.menciona_principal is False


def test_evaluar_caso_registra_el_error_sin_lanzar() -> None:
    resultado = evaluar_caso(_Falso(AnalystUnavailable("sin modelo")), "modelo", CASO)
    assert resultado.error == "sin modelo"
    assert resultado.frases == 0


def test_resumir_excluye_los_casos_con_error() -> None:
    buena = evaluar_caso(_Falso("Se generaron 6286.5 GWh. Listo. Fin."), "m", CASO)
    mala = evaluar_caso(_Falso(AnalystUnavailable("caído")), "m", CASO)
    metricas = resumir([buena, mala])
    assert metricas["casos"] == 2
    assert metricas["errores"] == 1
    assert metricas["menciona_principal_pct"] == 100.0


def test_escribir_informe_crea_tabla_y_textos(tmp_path: Path) -> None:
    resultados = [
        evaluar_caso(_Falso("Se generaron 6286.5 GWh. Fin."), "base", CASO),
        evaluar_caso(_Falso("Se generaron 1 GWh."), "ajustado", CASO),
    ]
    ruta = tmp_path / "informe.md"
    escribir_informe(resultados, ruta)
    texto = ruta.read_text(encoding="utf-8")
    assert "| Métrica | base | ajustado |" in texto
    assert "Se generaron 1 GWh." in texto
