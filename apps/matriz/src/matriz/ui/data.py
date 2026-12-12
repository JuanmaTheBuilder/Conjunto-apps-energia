"""Acceso a datos para la interfaz. Las páginas solo llaman a estas funciones.

Las funciones `cargar_*` se cachean con Streamlit para no volver a consultar (ni a leer el disco) al
cambiar de página. Usan el contenedor de `composition`, que es el único que conoce los adaptadores.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from matriz.application.get_demand import get_demand
from matriz.application.get_generation_mix import get_generation_mix
from matriz.application.get_spot_price import get_spot_price
from matriz.composition import Container, build_container
from matriz.config import load_settings
from matriz.domain.entities import DateRange


@st.cache_resource
def get_container() -> Container:
    return build_container(load_settings())


@st.cache_data(show_spinner=False, ttl=60 * 60)
def cargar_generacion(inicio: date, fin: date) -> pd.DataFrame:
    return get_generation_mix(get_container().xm, DateRange(inicio, fin))


@st.cache_data(show_spinner=False, ttl=60 * 60)
def cargar_demanda(inicio: date, fin: date) -> pd.DataFrame:
    return get_demand(get_container().xm, DateRange(inicio, fin))


@st.cache_data(show_spinner=False, ttl=60 * 60)
def cargar_precio(inicio: date, fin: date) -> pd.DataFrame:
    return get_spot_price(get_container().xm, DateRange(inicio, fin))
