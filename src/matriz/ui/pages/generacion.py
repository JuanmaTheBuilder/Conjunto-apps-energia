"""Página: generación por fuente."""

import streamlit as st

from matriz.domain.metrics import (
    diario_por_fuente,
    fuente_dominante,
    participacion_por_fuente,
    porcentaje_renovable,
    total,
)
from matriz.domain.summary import resumen_generacion
from matriz.i18n import t
from matriz.ui.components.analisis import panel_analisis
from matriz.ui.components.cargas import con_datos
from matriz.ui.components.filtros import rango_actual
from matriz.ui.components.formato import gwh_desde_kwh, numero
from matriz.ui.components.graficos import area_apilada, dona
from matriz.ui.components.kpis import mostrar_kpis
from matriz.ui.data import cargar_generacion

st.title(t("gen.titulo"))
st.caption(t("gen.subtitulo"))

rango = rango_actual()
mix = con_datos(cargar_generacion, rango)
if mix is None:
    st.stop()

dominante = fuente_dominante(mix)
mostrar_kpis(
    [
        (t("kpi.total_generacion"), gwh_desde_kwh(total(mix, "kwh"))),
        (t("kpi.renovable"), f"{numero(porcentaje_renovable(mix), 1)} %"),
        (t("kpi.dominante"), dominante or "—"),
    ]
)

diario = diario_por_fuente(mix).assign(gwh=lambda d: d["kwh"] / 1_000_000)
st.plotly_chart(
    area_apilada(
        diario,
        x="fecha",
        y="gwh",
        color="fuente",
        titulo=t("gen.area_titulo"),
        ejes={"fecha": t("gen.eje_fecha"), "gwh": t("gen.eje_gwh")},
    )
)

participacion = participacion_por_fuente(mix)
st.plotly_chart(dona(participacion, nombres="fuente", valores="kwh", titulo=t("gen.dona_titulo")))

panel_analisis("generacion", resumen_generacion(mix, rango))
