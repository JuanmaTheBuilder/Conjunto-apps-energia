import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pytest

from matriz.domain.entities import DateRange
from matriz.domain.transform import hourly_records_to_frame, split_range, wide_to_long

FIXTURES = Path(__file__).parent / "fixtures"


def _cargar_gene() -> list[dict[str, object]]:
    datos = json.loads((FIXTURES / "gene_recorte.json").read_text(encoding="utf-8"))
    items: list[dict[str, object]] = datos["Items"]
    return items


def test_date_range_rechaza_inicio_posterior_a_fin() -> None:
    with pytest.raises(ValueError):
        DateRange(date(2026, 2, 1), date(2026, 1, 1))


def test_date_range_cuenta_dias_inclusivos() -> None:
    assert DateRange(date(2026, 1, 1), date(2026, 1, 31)).days == 31


def test_split_range_parte_en_tramos_de_maximo_31_dias() -> None:
    tramos = split_range(DateRange(date(2026, 1, 1), date(2026, 3, 31)), max_days=31)
    assert all(t.days <= 31 for t in tramos)
    assert tramos[0].start == date(2026, 1, 1)
    assert tramos[-1].end == date(2026, 3, 31)


def test_split_range_no_deja_huecos_ni_solapes() -> None:
    tramos = split_range(DateRange(date(2026, 1, 1), date(2026, 4, 30)), max_days=31)
    for anterior, siguiente in zip(tramos, tramos[1:], strict=False):
        assert siguiente.start == anterior.end + timedelta(days=1)
    assert sum(t.days for t in tramos) == 120


def test_split_range_rango_corto_devuelve_un_solo_tramo() -> None:
    rng = DateRange(date(2026, 1, 1), date(2026, 1, 5))
    assert split_range(rng) == [rng]


def test_hourly_records_to_frame_aplana_las_entidades() -> None:
    df = hourly_records_to_frame(_cargar_gene())
    assert len(df) == 3  # recorte: 3 plantas en el fixture
    assert set(df.columns) >= {"Date", "code", "Hour01", "Hour24"}
    assert df.iloc[0]["code"] == "2QBW"


def test_wide_to_long_convierte_horas_en_timestamps() -> None:
    largo = wide_to_long(hourly_records_to_frame(_cargar_gene()))
    assert len(largo) == 3 * 24
    primera = largo.iloc[0]
    assert primera["timestamp"] == pd.Timestamp("2026-11-01 00:00")
    assert primera["value"] == pytest.approx(9782.47)
    assert largo["value"].dtype == "float64"


def test_wide_to_long_falla_si_faltan_columnas() -> None:
    with pytest.raises(ValueError, match="Faltan columnas"):
        wide_to_long(pd.DataFrame({"Date": ["2026-01-01"], "code": ["X"]}))


def test_valores_no_numericos_quedan_como_nan() -> None:
    df = pd.DataFrame(
        {"Date": ["2026-01-01"], "code": ["X"], **{f"Hour{h:02d}": ["abc"] for h in range(1, 25)}}
    )
    largo = wide_to_long(df)
    assert largo["value"].isna().all()
