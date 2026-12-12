import os
import time
from datetime import date
from pathlib import Path

import pandas as pd

from fake_xm import FakeXM
from matriz.domain.entities import DateRange
from matriz.infrastructure.parquet_cache import CachedXMData


def _envejecer(ruta: Path, dias: float) -> None:
    antiguo = time.time() - dias * 86_400
    os.utime(ruta, (antiguo, antiguo))


def _xm() -> FakeXM:
    return FakeXM(series={("Gene", "Recurso"): [("HID1", 1.0)]})


def test_segunda_consulta_sale_de_disco_sin_llamar_a_xm(tmp_path: Path) -> None:
    origen = _xm()
    cache = CachedXMData(origen, tmp_path)
    rng = DateRange(date(2026, 1, 1), date(2026, 1, 10))

    primera = cache.hourly("Gene", "Recurso", rng)
    segunda = cache.hourly("Gene", "Recurso", rng)

    assert len(origen.llamadas) == 1  # solo la primera descarga
    pd.testing.assert_frame_equal(primera, segunda)


def test_descarga_el_mes_completo_aunque_se_pida_un_dia(tmp_path: Path) -> None:
    origen = _xm()
    CachedXMData(origen, tmp_path).hourly(
        "Gene", "Recurso", DateRange(date(2026, 1, 3), date(2026, 1, 3))
    )
    _, _, pedido = origen.llamadas[0]
    assert pedido == DateRange(date(2026, 1, 1), date(2026, 1, 31))


def test_filtra_al_rango_pedido(tmp_path: Path) -> None:
    cache = CachedXMData(_xm(), tmp_path)
    datos = cache.hourly("Gene", "Recurso", DateRange(date(2026, 1, 3), date(2026, 1, 3)))
    assert datos["timestamp"].min() == pd.Timestamp("2026-01-03 00:00")
    assert datos["timestamp"].max() == pd.Timestamp("2026-01-03 23:00")


def test_mes_reciente_se_vuelve_a_pedir_si_el_archivo_es_viejo(tmp_path: Path) -> None:
    hoy = date.today()
    mes_actual = DateRange(hoy.replace(day=1), hoy)
    origen = _xm()
    cache = CachedXMData(origen, tmp_path)
    cache.hourly("Gene", "Recurso", mes_actual)
    ruta = tmp_path / f"Gene_Recurso_{hoy:%Y-%m}.parquet"
    _envejecer(ruta, dias=2)

    cache.hourly("Gene", "Recurso", mes_actual)

    assert len(origen.llamadas) == 2


def test_mes_cerrado_no_caduca(tmp_path: Path) -> None:
    origen = _xm()
    cache = CachedXMData(origen, tmp_path)
    rng = DateRange(date(2020, 1, 1), date(2020, 1, 5))
    cache.hourly("Gene", "Recurso", rng)
    _envejecer(tmp_path / "Gene_Recurso_2020-01.parquet", dias=365)

    cache.hourly("Gene", "Recurso", rng)

    assert len(origen.llamadas) == 1


def test_archivo_descargado_antes_del_cierre_se_renueva(tmp_path: Path) -> None:
    # Caso real: el mes de enero se descargó el 2 de enero, cuando aún estaba incompleto.
    # Aunque el mes ya sea antiguo, ese archivo NO debe tomarse como permanente.
    origen = _xm()
    cache = CachedXMData(origen, tmp_path)
    rng = DateRange(date(2020, 1, 1), date(2020, 1, 5))
    cache.hourly("Gene", "Recurso", rng)
    ruta = tmp_path / "Gene_Recurso_2020-01.parquet"
    fecha_descarga = time.mktime(date(2020, 1, 2).timetuple())
    os.utime(ruta, (fecha_descarga, fecha_descarga))

    cache.hourly("Gene", "Recurso", rng)

    assert len(origen.llamadas) == 2
