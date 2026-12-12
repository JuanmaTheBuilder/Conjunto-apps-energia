"""Prompt fijo del analista. La app y el entrenamiento usan lo mismo: deben coincidir siempre."""

from __future__ import annotations

from matriz.domain.summary import ChartSummary

SYSTEM_PROMPT = (
    "Eres un analista del sector eléctrico colombiano. Recibes un resumen de cifras de un gráfico "
    "con datos públicos de XM. Escribe un análisis de 3 a 5 frases, en español claro y sencillo. "
    "Usa solo las cifras que aparecen en el resumen; no inventes números, fechas ni causas. "
    "No uses listas ni títulos."
)


def mensajes_para(resumen: ChartSummary) -> list[dict[str, str]]:
    """Mensajes en formato de chat (sistema + usuario) para el modelo."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Resumen del gráfico:\n{resumen.as_text()}\n\nEscribe el análisis.",
        },
    ]
