"""
Paso 6: aplicación Streamlit para ver la producción esperada vs medida y las anomalías detectadas.

IMPORTANTE: los datos son SIMULADOS (no provienen de una planta real).

Ejecutar desde la carpeta del proyecto:  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parent
RUTA_PREDICCIONES = RAIZ / "datos" / "predicciones.csv"
RUTA_METRICAS = RAIZ / "datos" / "metricas.csv"

# Nombre que se muestra -> columna con la predicción (1 = anomalía)
METODOS = {"Residuo (A)": "pred_residuo", "Isolation Forest (B)": "pred_iforest"}


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee las predicciones y convierte la marca de tiempo a fecha y hora."""
    df = pd.read_csv(RUTA_PREDICCIONES)
    df["marca_tiempo"] = pd.to_datetime(df["marca_tiempo"])
    return df


@st.cache_data
def cargar_metricas() -> pd.DataFrame:
    return pd.read_csv(RUTA_METRICAS)


st.set_page_config(page_title="Detector de fallas - planta solar", layout="wide")
st.title("Detector de fallas y anomalías en una planta solar FV")
st.warning("Datos SIMULADOS: 100 kW en Medellín, 90 días. No son datos de una planta real.")

if not RUTA_PREDICCIONES.exists():
    st.error("No se encuentran los datos. Ejecuta antes los scripts de src/ en orden (simulacion, fallas, deteccion, evaluacion).")
    st.stop()

datos = cargar_datos()
metricas = cargar_metricas()

# ----- Controles en la barra lateral -----
st.sidebar.header("Opciones")
metodo = st.sidebar.selectbox("Método de detección", list(METODOS.keys()))
columna_pred = METODOS[metodo]

fecha_min = datos["marca_tiempo"].dt.date.min()
fecha_max = datos["marca_tiempo"].dt.date.max()
rango = st.sidebar.date_input("Rango de fechas", value=(fecha_min, fecha_max),
                              min_value=fecha_min, max_value=fecha_max)

# st.date_input devuelve una tupla con 2 fechas cuando el usuario elige inicio y fin.
# Mientras elige, puede devolver solo 1; en ese caso usamos el rango completo.
if isinstance(rango, tuple) and len(rango) == 2:
    inicio, fin = rango
else:
    inicio, fin = fecha_min, fecha_max

# Filtramos las filas del rango elegido
fechas = datos["marca_tiempo"].dt.date
df = datos[(fechas >= inicio) & (fechas <= fin)]

# ----- Gráfico: esperada vs medida, con anomalías en rojo -----
anomalias = df[df[columna_pred] == 1]

figura = go.Figure()
figura.add_trace(go.Scatter(x=df["marca_tiempo"], y=df["potencia_esperada_kw"],
                            name="Esperada", line=dict(color="#1f77b4", width=1)))
figura.add_trace(go.Scatter(x=df["marca_tiempo"], y=df["potencia_medida_kw"],
                            name="Medida", line=dict(color="#7f7f7f", width=1)))
figura.add_trace(go.Scatter(x=anomalias["marca_tiempo"], y=anomalias["potencia_medida_kw"],
                            name="Anomalía detectada", mode="markers",
                            marker=dict(color="red", size=6)))
figura.update_layout(yaxis_title="Potencia (kW)", xaxis_title="Fecha y hora",
                     height=450, legend=dict(orientation="h", y=1.1))
st.plotly_chart(figura, width="stretch")

col1, col2 = st.columns(2)
col1.metric("Anomalías detectadas en el rango", int(len(anomalias)))
col2.metric("Horas con falla real en el rango", int(df["etiqueta_real"].sum()))

# ----- Tabla de métricas (calculadas sobre los 90 días completos) -----
st.subheader(f"Métricas: {metodo}")
st.caption("Se calculan sobre los 90 días completos, no sobre el rango elegido.")
tabla = metricas[metricas["metodo"] == metodo].drop(columns="metodo")
st.dataframe(tabla.round(3), hide_index=True, width="stretch")

# ----- Cómo funciona -----
st.subheader("Cómo funciona")
st.markdown(
    "1. Se simula la producción esperada de la planta con pvlib y clima aleatorio.\n"
    "2. Se crea una producción medida inyectando fallas conocidas (suciedad, sombra, inversor, sensor).\n"
    "3. El método A marca anomalía si la medida se aleja más de ~10 % de lo esperado.\n"
    "4. El método B (Isolation Forest) marca como anómalas las combinaciones de valores más raras.\n"
    "5. Se comparan las anomalías con las fallas reales y se calculan precisión, recall y F1."
)
