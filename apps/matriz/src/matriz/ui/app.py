"""Punto de entrada de Streamlit. Ejecutar con: streamlit run src/matriz/ui/app.py"""

from pathlib import Path

import streamlit as st

from matriz.i18n import t
from matriz.ui.components.filtros import sidebar_rango

# Rutas absolutas: así la app funciona también lanzada desde streamlit_app.py.
PAGINAS = Path(__file__).resolve().parent / "pages"


def main() -> None:
    st.set_page_config(page_title=t("app.title"), layout="wide")
    sidebar_rango()
    paginas = [
        st.Page(PAGINAS / "generacion.py", title=t("nav.generacion"), default=True),
        st.Page(PAGINAS / "demanda.py", title=t("nav.demanda")),
        st.Page(PAGINAS / "precio.py", title=t("nav.precio")),
    ]
    st.navigation(paginas).run()


main()
