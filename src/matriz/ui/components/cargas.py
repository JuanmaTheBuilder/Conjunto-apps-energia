"""Muestra el estado de una carga de datos: error, vacío o los datos listos."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date

import pandas as pd
import streamlit as st

from matriz.domain.entities import DateRange
from matriz.domain.errors import XMUnavailable
from matriz.i18n import t


def con_datos(
    cargador: Callable[[date, date], pd.DataFrame], rango: DateRange
) -> pd.DataFrame | None:
    """Devuelve los datos, o None si no se pudieron cargar (y ya se mostró el aviso en pantalla)."""
    try:
        datos = cargador(rango.start, rango.end)
    except XMUnavailable as exc:
        st.error(t("common.error_xm", detalle=str(exc)))
        return None
    if datos.empty:
        st.info(t("common.sin_datos"))
        return None
    return datos
