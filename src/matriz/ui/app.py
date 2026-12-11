"""Punto de entrada de Streamlit. Ejecutar con: streamlit run src/matriz/ui/app.py"""

import streamlit as st

from matriz.i18n import t


def main() -> None:
    st.set_page_config(page_title=t("app.title"), layout="wide")
    st.title(t("app.title"))
    st.caption(t("app.subtitle"))
    st.info(t("app.placeholder"))


main()
