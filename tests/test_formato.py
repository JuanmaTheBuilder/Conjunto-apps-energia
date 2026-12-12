from datetime import datetime

from matriz.ui.components.formato import cop_kwh, gwh_desde_kwh, hora, numero


def test_numero_usa_punto_para_miles_y_coma_para_decimales() -> None:
    assert numero(1234567.8, 1) == "1.234.567,8"


def test_numero_sin_decimales() -> None:
    assert numero(1234.4) == "1.234"


def test_gwh_desde_kwh() -> None:
    assert gwh_desde_kwh(217_213_000_000) == "217.213,0 GWh"


def test_cop_kwh() -> None:
    assert cop_kwh(850.4) == "850 COP/kWh"


def test_hora_muestra_dia_y_hora_con_dos_digitos() -> None:
    assert hora(datetime(2026, 11, 3, 9, 0)) == "03/11 09:00"
