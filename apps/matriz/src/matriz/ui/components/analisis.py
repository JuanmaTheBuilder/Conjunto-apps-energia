"""Botón "Analizar con IA" y el panel con el resultado. Se dibuja debajo de cada gráfico."""

from __future__ import annotations

import streamlit as st

from matriz.application.analyze_chart import analyze_chart
from matriz.domain.summary import ChartSummary
from matriz.i18n import t
from matriz.ui import data


def panel_analisis(clave: str, resumen: ChartSummary) -> None:
    """`clave` identifica el gráfico. El resultado se guarda junto al resumen con el que se generó,
    así no se muestra un análisis viejo si el usuario cambió el rango de fechas.

    Si no hay modelo configurado (p. ej. en el despliegue público), no se dibuja nada."""
    if not data.get_container().ia_activada:
        return
    texto_resumen = resumen.as_text()
    clave_estado = f"analisis_{clave}"

    if st.button(t("ia.boton"), key=f"boton_{clave}"):
        with st.spinner(t("ia.pensando")):
            resultado = analyze_chart(data.get_container().analyst, resumen)
        st.session_state[clave_estado] = (texto_resumen, resultado)

    guardado = st.session_state.get(clave_estado)
    if not guardado or guardado[0] != texto_resumen:
        return

    resultado = guardado[1]
    with st.container(border=True):
        st.markdown(f"**{t('ia.titulo')}**")
        if resultado.texto is None:
            st.info(t("ia.no_disponible", motivo=resultado.motivo or ""))
            return
        st.write(resultado.texto)
        if resultado.sin_respaldo:
            st.warning(t("ia.sin_respaldo", cifras=", ".join(resultado.sin_respaldo)))
        st.caption(t("ia.aviso_modelo"))
