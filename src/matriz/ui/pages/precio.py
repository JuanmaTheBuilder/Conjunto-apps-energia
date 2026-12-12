"""Página: precio de bolsa."""

import streamlit as st

from matriz.domain.metrics import perfil_horario, resumen_precio
from matriz.domain.summary import resumen_precio_bolsa
from matriz.i18n import t
from matriz.ui.components.analisis import panel_analisis
from matriz.ui.components.cargas import con_datos
from matriz.ui.components.filtros import rango_actual
from matriz.ui.components.formato import cop_kwh, hora
from matriz.ui.components.graficos import lineas
from matriz.ui.components.kpis import mostrar_kpis
from matriz.ui.data import cargar_precio

st.title(t("precio.titulo"))
st.caption(t("precio.subtitulo"))

rango = rango_actual()
precio = con_datos(cargar_precio, rango)
if precio is None:
    st.stop()

resumen = resumen_precio(precio)
mostrar_kpis(
    [
        (t("precio.promedio"), cop_kwh(resumen.promedio)),
        (t("precio.maximo"), cop_kwh(resumen.maximo)),
        (t("precio.minimo"), cop_kwh(resumen.minimo)),
    ]
)
st.caption(
    f"{t('precio.maximo')}: {hora(resumen.hora_maximo)}"
    f" · {t('precio.minimo')}: {hora(resumen.hora_minimo)}"
)

st.plotly_chart(
    lineas(
        precio,
        x="timestamp",
        y="precio",
        color=None,
        titulo=t("precio.linea_titulo"),
        ejes={"timestamp": t("precio.eje_hora"), "precio": t("precio.eje_precio")},
    )
)

perfil = perfil_horario(precio, "precio")
st.plotly_chart(
    lineas(
        perfil,
        x="hora",
        y="precio",
        color=None,
        titulo=t("precio.perfil_titulo"),
        ejes={"hora": t("precio.eje_hora_dia"), "precio": t("precio.eje_precio")},
    )
)

panel_analisis("precio", resumen_precio_bolsa(precio, rango))
