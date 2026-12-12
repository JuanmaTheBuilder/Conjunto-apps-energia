"""Filtro de fechas de la barra lateral. Lo dibuja la app; las páginas solo lo leen."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from matriz.domain.entities import DateRange
from matriz.i18n import t

CLAVE_RANGO = "rango_fechas"
DIAS_PERIODO = 30
DIAS_RETRASO_XM = 3
PRIMER_DIA_PERMITIDO = date(2015, 1, 1)


def _rango_por_defecto(hoy: date) -> DateRange:
    fin = hoy - timedelta(days=DIAS_RETRASO_XM)
    return DateRange(fin - timedelta(days=DIAS_PERIODO - 1), fin)


def sidebar_rango() -> None:
    """Dibuja el selector de fechas en la barra lateral (se llama una sola vez, desde la app)."""
    hoy = date.today()
    defecto = _rango_por_defecto(hoy)
    with st.sidebar:
        st.header(t("filtro.titulo"))
        st.date_input(
            t("filtro.rango"),
            value=(defecto.start, defecto.end),
            min_value=PRIMER_DIA_PERMITIDO,
            max_value=hoy,
            key=CLAVE_RANGO,
        )
        st.caption(t("filtro.nota"))


def rango_actual() -> DateRange:
    """Rango elegido en la barra lateral. Si no hay un rango completo, usa el de por defecto."""
    valor = st.session_state.get(CLAVE_RANGO)
    if isinstance(valor, tuple) and len(valor) == 2:
        inicio, fin = valor
        if isinstance(inicio, date) and isinstance(fin, date) and inicio <= fin:
            return DateRange(inicio, fin)
    return _rango_por_defecto(date.today())
