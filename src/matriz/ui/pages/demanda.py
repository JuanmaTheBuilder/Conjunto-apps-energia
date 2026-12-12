"""Página: demanda comercial y real."""

import pandas as pd
import streamlit as st

from matriz.domain.metrics import hora_de_maximo, total
from matriz.domain.summary import resumen_demanda
from matriz.i18n import t
from matriz.ui.components.analisis import panel_analisis
from matriz.ui.components.cargas import con_datos
from matriz.ui.components.filtros import rango_actual
from matriz.ui.components.formato import gwh_desde_kwh, hora
from matriz.ui.components.graficos import lineas
from matriz.ui.components.kpis import mostrar_kpis
from matriz.ui.data import cargar_demanda

st.title(t("demanda.titulo"))
st.caption(t("demanda.subtitulo"))

rango = rango_actual()
demanda = con_datos(cargar_demanda, rango)
if demanda is None:
    st.stop()

mostrar_kpis(
    [
        (t("demanda.total_comercial"), gwh_desde_kwh(total(demanda, "comercial"))),
        (t("demanda.total_real"), gwh_desde_kwh(total(demanda, "real"))),
        (t("demanda.pico"), hora(hora_de_maximo(demanda, "real"))),
    ]
)

# Formato largo: una fila por hora y serie, para que Plotly dibuje dos líneas.
largo = pd.melt(
    demanda,
    id_vars=["timestamp"],
    value_vars=["comercial", "real"],
    var_name="serie",
    value_name="kwh",
).assign(gwh=lambda d: d["kwh"] / 1_000_000)
largo["serie"] = largo["serie"].map(
    {"comercial": t("demanda.serie_comercial"), "real": t("demanda.serie_real")}
)

st.plotly_chart(
    lineas(
        largo,
        x="timestamp",
        y="gwh",
        color="serie",
        titulo=t("demanda.linea_titulo"),
        ejes={"timestamp": t("demanda.eje_hora"), "gwh": t("demanda.eje_gwh")},
    )
)

panel_analisis("demanda", resumen_demanda(demanda, rango))
