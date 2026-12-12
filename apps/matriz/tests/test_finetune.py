"""Pruebas del ajuste fino que no necesitan descargar ni entrenar el modelo."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from training import finetune
from training.finetune import IGNORAR, cargar_mensajes, codificar, enmascarar_etiquetas


class _TokenizadorFalso:
    """Imita al tokenizador: una plantilla de chat en texto y un id por carácter."""

    def apply_chat_template(
        self,
        mensajes: list[dict[str, str]],
        add_generation_prompt: bool = False,
        tokenize: bool = False,
    ) -> str:
        texto = "".join(f"<{m['role']}>{m['content']}</>" for m in mensajes)
        return texto + ("<assistant>" if add_generation_prompt else "")

    def __call__(self, texto: str, add_special_tokens: bool = False) -> dict[str, list[int]]:
        return {"input_ids": [ord(c) for c in texto]}


MENSAJES: list[dict[str, str]] = [
    {"role": "system", "content": "Analista"},
    {"role": "user", "content": "Resumen"},
    {"role": "assistant", "content": "Respuesta"},
]


def test_enmascarar_ignora_el_prompt_y_aprende_la_respuesta() -> None:
    etiquetas = enmascarar_etiquetas([1, 2], [1, 2, 3, 4])
    assert etiquetas == [IGNORAR, IGNORAR, 3, 4]


def test_enmascarar_rechaza_un_prompt_que_no_es_prefijo() -> None:
    with pytest.raises(ValueError):
        enmascarar_etiquetas([9, 2], [1, 2, 3])


def test_codificar_solo_deja_visible_la_respuesta_del_asistente() -> None:
    ejemplo = codificar(_TokenizadorFalso(), MENSAJES)
    assert ejemplo is not None
    ids, etiquetas = ejemplo
    texto_prompt = "<system>Analista</><user>Resumen</><assistant>"
    assert etiquetas[: len(texto_prompt)] == [IGNORAR] * len(texto_prompt)
    assert etiquetas[len(texto_prompt) :] == ids[len(texto_prompt) :]
    assert len(ids) == len(etiquetas)


def test_codificar_descarta_el_ejemplo_si_el_prompt_llena_el_limite(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(finetune, "MAX_TOKENS", 10)
    assert codificar(_TokenizadorFalso(), MENSAJES) is None


def test_codificar_recorta_la_respuesta_y_mantiene_alineadas_ids_y_etiquetas(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # El prompt mide 46 caracteres: con 50 entra y solo queda un poco de respuesta.
    monkeypatch.setattr(finetune, "MAX_TOKENS", 50)
    ejemplo = codificar(_TokenizadorFalso(), MENSAJES)
    assert ejemplo is not None
    ids, etiquetas = ejemplo
    assert len(ids) == len(etiquetas) == 50
    assert any(e != IGNORAR for e in etiquetas)


def test_cargar_mensajes_lee_el_jsonl(tmp_path: Path) -> None:
    ruta = tmp_path / "train.jsonl"
    filas: list[dict[str, Any]] = [{"messages": MENSAJES}, {"messages": MENSAJES[:2]}]
    ruta.write_text("\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
    assert cargar_mensajes(ruta) == [MENSAJES, MENSAJES[:2]]


def test_el_dataset_real_tiene_roles_en_orden() -> None:
    """Cada conversación debe ser sistema, usuario, asistente; si no, el enmascarado falla."""
    conversaciones = cargar_mensajes(Path("training/data/train.jsonl"))
    assert conversaciones
    for mensajes in conversaciones:
        assert [m["role"] for m in mensajes] == ["system", "user", "assistant"]
