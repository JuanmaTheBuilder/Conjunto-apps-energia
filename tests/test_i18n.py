import pytest

from matriz.i18n import t


def test_devuelve_el_texto_en_espanol() -> None:
    assert t("app.title") == "Matriz energética de Colombia"


def test_clave_inexistente_falla() -> None:
    with pytest.raises(KeyError):
        t("clave.que.no.existe")
