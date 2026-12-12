import pytest

from matriz.domain.sources import Fuente, classify_source


@pytest.mark.parametrize(
    ("entrada", "esperada"),
    [
        ("AGUA", Fuente.HIDRAULICA),
        ("GAS", Fuente.TERMICA_GAS),
        ("CARBON", Fuente.TERMICA_CARBON),
        ("ACPM", Fuente.TERMICA_LIQUIDOS),
        ("RAD SOLAR", Fuente.SOLAR),
        ("VIENTO", Fuente.EOLICA),
        ("BAGAZO", Fuente.BIOMASA),
    ],
)
def test_clasifica_las_fuentes_de_xm(entrada: str, esperada: Fuente) -> None:
    assert classify_source(entrada) is esperada


def test_ignora_mayusculas_y_espacios() -> None:
    assert classify_source("  agua ") is Fuente.HIDRAULICA


def test_fuente_desconocida_va_a_otras() -> None:
    assert classify_source("FUENTE_NUEVA") is Fuente.OTRAS


@pytest.mark.parametrize("vacio", [None, ""])
def test_sin_fuente_va_a_otras(vacio: str | None) -> None:
    assert classify_source(vacio) is Fuente.OTRAS
