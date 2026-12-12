"""Sprint 6: compara el modelo base con el modelo ajustado sobre los casos de evaluación.

Los casos (training/data/eval.jsonl) son de noviembre de 2026, un mes que NO está en el
entrenamiento. Para cada caso medimos:
- cifras sin respaldo: números del análisis que no aparecen en el resumen (alucinaciones).
- menciona la principal: si el análisis incluye la cifra principal de la referencia.
- frases: cuántas frases escribió (la consigna pide 3 a 5).
- segundos: tiempo de respuesta.

Uso (con Ollama abierto y los modelos creados):
    python -m training.evaluate
Escribe el informe en training/output/eval_report.md.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import statistics
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from matriz.config import load_settings
from matriz.domain.errors import AnalystUnavailable
from matriz.domain.grounding import cifras_sin_respaldo_texto
from matriz.infrastructure.ollama_analyst import OllamaAnalyst

log = logging.getLogger(__name__)

RUTA_EVAL = Path("training/data/eval.jsonl")
RUTA_INFORME = Path("training/output/eval_report.md")
MODELOS_POR_DEFECTO = ("qwen2.5:0.5b", "matriz-analista")
FRASES_MIN = 3
FRASES_MAX = 5

_CIFRA_CON_UNIDAD = re.compile(r"(\d+(?:\.\d+)?)\s*(?:GWh|COP)")


class _Chat(Protocol):
    def chat(self, mensajes: list[dict[str, str]]) -> str: ...


@dataclass(frozen=True)
class Resultado:
    modelo: str
    tipo: str
    periodo: str
    analisis: str
    error: str | None
    segundos: float
    sin_respaldo: tuple[str, ...]
    menciona_principal: bool
    frases: int


def cifra_principal(referencia: str) -> str:
    """La primera cifra con unidad (GWh o COP) de la referencia: el dato principal del gráfico.

    Se usan las unidades porque las referencias empiezan a menudo por el número de días
    ("En 11 días…"), que no es el dato que el análisis debe citar.
    """
    coincidencia = _CIFRA_CON_UNIDAD.search(referencia)
    return coincidencia.group(1) if coincidencia else ""


def contar_frases(texto: str) -> int:
    """Cuenta frases: bloques que terminan en . ! o ? seguidos de espacio."""
    return len([f for f in re.split(r"(?<=[.!?])\s+", texto.strip()) if f])


def evaluar_caso(analista: _Chat, modelo: str, caso: dict[str, Any]) -> Resultado:
    """Ejecuta un caso con un modelo y calcula sus métricas. Nunca lanza: registra el error."""
    inicio = time.perf_counter()
    try:
        analisis = analista.chat(caso["messages"])
    except AnalystUnavailable as exc:
        log.error("Caso %s (%s) falló: %s", caso["tipo"], caso["periodo"], exc)
        return Resultado(modelo, caso["tipo"], caso["periodo"], "", str(exc), 0.0, (), False, 0)
    segundos = time.perf_counter() - inicio
    principal = cifra_principal(caso["referencia"])
    return Resultado(
        modelo=modelo,
        tipo=caso["tipo"],
        periodo=caso["periodo"],
        analisis=analisis,
        error=None,
        segundos=segundos,
        sin_respaldo=tuple(cifras_sin_respaldo_texto(analisis, caso["resumen"])),
        menciona_principal=bool(principal) and principal in analisis,
        frases=contar_frases(analisis),
    )


def resumir(resultados: Sequence[Resultado]) -> dict[str, float]:
    """Métricas agregadas de un modelo (solo casos sin error)."""
    buenos = [r for r in resultados if r.error is None]
    if not buenos:
        return {"casos": len(resultados), "errores": len(resultados)}
    return {
        "casos": len(resultados),
        "errores": len(resultados) - len(buenos),
        "casos_con_cifra_inventada": sum(1 for r in buenos if r.sin_respaldo),
        "cifras_inventadas": sum(len(r.sin_respaldo) for r in buenos),
        "menciona_principal_pct": 100 * sum(r.menciona_principal for r in buenos) / len(buenos),
        "frases_en_rango_pct": 100
        * sum(FRASES_MIN <= r.frases <= FRASES_MAX for r in buenos)
        / len(buenos),
        "segundos_medios": statistics.mean(r.segundos for r in buenos),
    }


def escribir_informe(resultados: Sequence[Resultado], ruta: Path) -> None:
    """Informe en Markdown: tabla comparativa, detalle por caso y textos generados."""
    modelos = list(dict.fromkeys(r.modelo for r in resultados))
    lineas = [
        "# Evaluación: modelo base vs. modelo ajustado",
        "",
        f"Casos: {len(resultados) // max(len(modelos), 1)} por modelo "
        "(periodo de evaluación, fuera del entrenamiento).",
        "",
        "| Métrica | " + " | ".join(modelos) + " |",
        "|---|" + "---|" * len(modelos),
    ]
    resumenes = {m: resumir([r for r in resultados if r.modelo == m]) for m in modelos}
    etiquetas = [
        ("errores", "Casos con error"),
        ("casos_con_cifra_inventada", "Casos con alguna cifra inventada"),
        ("cifras_inventadas", "Cifras inventadas (total)"),
        ("menciona_principal_pct", "Menciona la cifra principal (%)"),
        ("frases_en_rango_pct", "Entre 3 y 5 frases (%)"),
        ("segundos_medios", "Segundos por análisis (medio)"),
    ]
    for clave, texto in etiquetas:
        celdas = [f"{resumenes[m][clave]:.1f}" if clave in resumenes[m] else "-" for m in modelos]
        lineas.append(f"| {texto} | " + " | ".join(celdas) + " |")

    lineas += ["", "## Textos generados", ""]
    for i, r in enumerate(resultados, start=1):
        lineas.append(f"### {i}. {r.tipo} · {r.periodo} · {r.modelo}")
        if r.error:
            lineas.append(f"Error: {r.error}")
        else:
            cifras = ", ".join(r.sin_respaldo) if r.sin_respaldo else "ninguna"
            lineas.append(f"Cifras sin respaldo: {cifras}. Frases: {r.frases}.")
            lineas += ["", f"> {r.analisis}"]
        lineas.append("")

    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Evalúa modelos de análisis con Ollama.")
    parser.add_argument("--modelos", nargs="+", default=list(MODELOS_POR_DEFECTO))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    ajustes = load_settings()
    casos = [
        json.loads(linea) for linea in RUTA_EVAL.read_text(encoding="utf-8").splitlines() if linea
    ]
    resultados: list[Resultado] = []
    for modelo in args.modelos:
        analista = OllamaAnalyst(modelo, base_url=ajustes.ollama_url)
        for caso in casos:
            resultado = evaluar_caso(analista, modelo, caso)
            resultados.append(resultado)
            print(f"{modelo:<18} {caso['tipo']:<10} {resultado.error or 'ok'}")
    escribir_informe(resultados, RUTA_INFORME)
    print(f"Informe escrito en {RUTA_INFORME}")


if __name__ == "__main__":
    main()
