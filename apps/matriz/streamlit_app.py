"""Punto de entrada para Streamlit Community Cloud: streamlit run streamlit_app.py

Hace importable el paquete `matriz` desde `src/` sin instalarlo y ejecuta la app real
(`src/matriz/ui/app.py`). En local sigue funcionando `streamlit run src/matriz/ui/app.py`.
"""

import runpy
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

runpy.run_path(str(SRC / "matriz" / "ui" / "app.py"), run_name="__main__")
