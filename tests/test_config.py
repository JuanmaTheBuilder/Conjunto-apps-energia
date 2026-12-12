from pathlib import Path

from matriz.config import load_settings


def test_valores_por_defecto() -> None:
    settings = load_settings({})
    assert settings.analyst_backend == "null"
    assert settings.analyst_model == "qwen2.5:0.5b"
    assert settings.ollama_url == "http://localhost:11434"
    assert settings.cache_dir == Path("data/cache")


def test_el_entorno_sobrescribe_los_valores() -> None:
    settings = load_settings({"ANALYST_BACKEND": "ollama", "ANALYST_MODEL": "matriz-analista"})
    assert settings.analyst_backend == "ollama"
    assert settings.analyst_model == "matriz-analista"
