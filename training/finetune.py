"""Sprint 6: ajuste fino (LoRA) del modelo base en CPU, usando training/data/train.jsonl.

Idea general:
- Partimos de Qwen2.5-0.5B-Instruct (un modelo pequeño que ya sabe hablar español).
- LoRA añade matrices pequeñas a las capas de atención y solo se entrenan esas (~1 % de los pesos).
- La pérdida se calcula solo sobre la respuesta del asistente: el modelo aprende a redactar
  el análisis, no a repetir el resumen.
- Al terminar, las matrices se fusionan con el modelo base y se guarda un modelo normal en
  training/output/merged/, listo para importarse en Ollama (ver training/Modelfile).

Uso (desde la raíz del repo, con el entorno de entrenamiento instalado):
    python -m training.finetune              # entrenamiento completo
    python -m training.finetune --limite 16 --epocas 1   # prueba rápida
"""

from __future__ import annotations

import argparse
import json
import logging
import random
import time
from pathlib import Path
from typing import Any

# torch, peft y transformers se importan dentro de las funciones que los usan: así las pruebas
# de este módulo corren sin instalar el extra [train].
log = logging.getLogger(__name__)

MODELO_BASE = "Qwen/Qwen2.5-0.5B-Instruct"
RUTA_DATOS = Path("training/data/train.jsonl")
CARPETA_SALIDA = Path("training/output")
MAX_TOKENS = 512
EPOCAS = 2
EJEMPLOS_POR_PASO = 8  # ejemplos acumulados antes de cada paso del optimizador
TASA_APRENDIZAJE = 2e-4
LORA_R = 16
LORA_ALPHA = 32
LORA_DROPOUT = 0.05
MODULOS_LORA = ["q_proj", "k_proj", "v_proj", "o_proj"]
SEMILLA = 42
IGNORAR = -100  # etiqueta que la pérdida de PyTorch ignora

Ejemplo = tuple[list[int], list[int]]  # (ids de entrada, etiquetas)


def cargar_mensajes(ruta: Path) -> list[list[dict[str, str]]]:
    """Lee el JSONL del dataset y devuelve las conversaciones (sistema, usuario, asistente)."""
    conversaciones: list[list[dict[str, str]]] = []
    with ruta.open(encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.strip():
                conversaciones.append(json.loads(linea)["messages"])
    return conversaciones


def enmascarar_etiquetas(ids_prompt: list[int], ids_completos: list[int]) -> list[int]:
    """Etiquetas para la pérdida: el prompt se ignora (-100) y solo cuenta la respuesta.

    `ids_completos` debe empezar con exactamente los `ids_prompt`; si no, la conversación
    está mal formada y se rechaza en vez de entrenar con etiquetas desalineadas.
    """
    if ids_completos[: len(ids_prompt)] != ids_prompt:
        raise ValueError("el prompt no es prefijo de la conversación completa")
    return [IGNORAR] * len(ids_prompt) + ids_completos[len(ids_prompt) :]


def codificar(tokenizer: Any, mensajes: list[dict[str, str]]) -> Ejemplo | None:
    """Convierte una conversación en ids y etiquetas. Devuelve None si no queda respuesta visible.

    Se usa la plantilla de chat oficial de Qwen. El prompt termina donde empieza la respuesta
    del asistente; todo lo que viene después (la respuesta y su fin de turno) es lo que se aprende.
    """
    texto_prompt: str = tokenizer.apply_chat_template(
        mensajes[:-1], add_generation_prompt=True, tokenize=False
    )
    texto_completo: str = tokenizer.apply_chat_template(mensajes, tokenize=False)
    ids_prompt = tokenizer(texto_prompt, add_special_tokens=False)["input_ids"]
    ids = tokenizer(texto_completo, add_special_tokens=False)["input_ids"]
    etiquetas = enmascarar_etiquetas(ids_prompt, ids)
    # Se recorta después de enmascarar: así ids y etiquetas siempre tienen la misma longitud.
    ids, etiquetas = ids[:MAX_TOKENS], etiquetas[:MAX_TOKENS]
    if all(e == IGNORAR for e in etiquetas):
        return None  # el prompt ya llena el límite: no hay nada que aprender
    return ids, etiquetas


def _crear_modelo() -> tuple[Any, Any]:
    """Carga el modelo base en fp32 (CPU) y le añade las matrices LoRA."""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODELO_BASE)
    base = AutoModelForCausalLM.from_pretrained(MODELO_BASE, dtype=torch.float32)
    base.config.use_cache = False  # la caché solo sirve para generar, no para entrenar
    configuracion = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        target_modules=MODULOS_LORA,
        task_type="CAUSAL_LM",
    )
    modelo = get_peft_model(base, configuracion)
    entrenables = sum(p.numel() for p in modelo.parameters() if p.requires_grad)
    total = sum(p.numel() for p in modelo.parameters())
    log.info(
        "Parámetros entrenables: %s de %s (%.2f %%)", entrenables, total, 100 * entrenables / total
    )
    return tokenizer, modelo


def entrenar(limite: int | None = None, epocas: int = EPOCAS) -> Path:
    """Entrena el adaptador LoRA y guarda el modelo fusionado. Devuelve la carpeta del modelo."""
    import torch

    torch.manual_seed(SEMILLA)
    tokenizer, modelo = _crear_modelo()

    conversaciones = cargar_mensajes(RUTA_DATOS)
    if limite is not None:
        conversaciones = conversaciones[:limite]
    ejemplos = [e for m in conversaciones if (e := codificar(tokenizer, m)) is not None]
    log.info("Ejemplos listos: %s (de %s conversaciones)", len(ejemplos), len(conversaciones))

    parametros = [p for p in modelo.parameters() if p.requires_grad]
    optimizador = torch.optim.AdamW(parametros, lr=TASA_APRENDIZAJE)
    modelo.train()
    inicio = time.time()
    for epoca in range(epocas):
        random.Random(SEMILLA + epoca).shuffle(ejemplos)
        for paso, (ids, etiquetas) in enumerate(ejemplos, start=1):
            entrada = torch.tensor([ids])
            salida = modelo(input_ids=entrada, labels=torch.tensor([etiquetas]))
            (salida.loss / EJEMPLOS_POR_PASO).backward()
            if paso % EJEMPLOS_POR_PASO == 0 or paso == len(ejemplos):
                optimizador.step()
                optimizador.zero_grad()
            if paso % 50 == 0:
                log.info(
                    "época %s · ejemplo %s/%s · pérdida %.4f · %.0f s",
                    epoca + 1,
                    paso,
                    len(ejemplos),
                    salida.loss.item(),
                    time.time() - inicio,
                )

    adaptador = CARPETA_SALIDA / "adaptador"
    modelo.save_pretrained(adaptador)
    fusionado = modelo.merge_and_unload()
    destino = CARPETA_SALIDA / "merged"
    fusionado.save_pretrained(destino, safe_serialization=True)
    tokenizer.save_pretrained(destino)
    log.info("Modelo fusionado guardado en %s (%.0f min)", destino, (time.time() - inicio) / 60)
    return destino


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Ajusta el modelo con LoRA sobre el dataset.")
    parser.add_argument("--limite", type=int, default=None, help="usar solo N conversaciones")
    parser.add_argument("--epocas", type=int, default=EPOCAS)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    entrenar(limite=args.limite, epocas=args.epocas)


if __name__ == "__main__":
    main()
