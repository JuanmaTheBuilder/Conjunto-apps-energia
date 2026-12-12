"""Aplicación Streamlit: pronóstico de producción fotovoltaica (planta SIMULADA de 100 kW, Medellín).

Ejecutar:  streamlit run app.py
Lee los archivos que generan los pasos 2-5 (no reentrena el modelo).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parent
DATOS = RAIZ / "datos"
HORIZONTES = [24, 48, 72]


@st.cache_data
def cargar():
    """Lee las predicciones, las métricas globales y la fuente del clima."""
    pred = pd.read_csv(DATOS / "predicciones.csv", parse_dates=["fecha_hora"])
    met = pd.read_csv(DATOS / "metricas.csv")
    fuente = (DATOS / "fuente_clima.txt").read_text(encoding="utf-8").splitlines()[0]
    return pred, met, fuente


def mae(real, pred):
    return float(np.mean(np.abs(real - pred)))


def rmse(real, pred):
    return float(np.sqrt(np.mean((real - pred) ** 2)))


pred, metricas, fuente = cargar()

st.set_page_config(page_title="Pronóstico solar", layout="wide")
st.title("Pronóstico de generación fotovoltaica a 24-72 h")
st.warning(
    "La producción es SIMULADA: no hay una planta real. El clima usado es "
    + ("histórico real de Open-Meteo." if fuente == "open-meteo" else "sintético (semilla fija).")
)

# Selectores: fecha de inicio (dentro del periodo de prueba) y horizonte
inicio_min = pred["fecha_hora"].min().date()
inicio_max = (pred["fecha_hora"].max() - pd.Timedelta(hours=72)).date()
col1, col2 = st.columns(2)
fecha = col1.date_input("Fecha de inicio", value=inicio_min,
                        min_value=inicio_min, max_value=inicio_max)
horizonte = col2.selectbox("Horizonte (horas)", HORIZONTES, index=0)

# Ventana: las horas que cubre el pronóstico que empieza en la fecha elegida
ini = pd.Timestamp(fecha)
fin = ini + pd.Timedelta(hours=horizonte)
ventana = pred[(pred["fecha_hora"] >= ini) & (pred["fecha_hora"] < fin)]
col_pred, col_base = f"pred_{horizonte}", f"base_{horizonte}"

# Gráfico: real vs pronóstico del modelo vs línea base
fig = go.Figure()
fig.add_scatter(x=ventana["fecha_hora"], y=ventana["real_kw"], name="Real (simulada)",
                line=dict(color="black"))
fig.add_scatter(x=ventana["fecha_hora"], y=ventana[col_pred],
                name=f"Pronóstico modelo ({horizonte} h)", line=dict(color="royalblue"))
fig.add_scatter(x=ventana["fecha_hora"], y=ventana[col_base],
                name="Línea base (misma hora, H h antes)",
                line=dict(color="darkorange", dash="dash"))
fig.update_layout(yaxis_title="Potencia (kW)", xaxis_title="Hora local",
                  legend=dict(orientation="h", y=-0.2), height=420,
                  margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, width="stretch")

# Tabla de métricas: la ventana elegida (solo horas de sol) y el periodo completo
de_dia = ventana[ventana["radiacion_global"] > 0] if "radiacion_global" in ventana else ventana
de_dia = de_dia[de_dia["real_kw"].notna()]
filas = []
for nombre, col in [("Modelo", col_pred), ("Línea base", col_base)]:
    if len(de_dia):
        ventana_mae, ventana_rmse = mae(de_dia["real_kw"], de_dia[col]), rmse(de_dia["real_kw"], de_dia[col])
    else:
        ventana_mae = ventana_rmse = float("nan")
    fila_global = metricas[(metricas["horizonte_h"] == horizonte) &
                           (metricas["metodo"] == ("modelo" if nombre == "Modelo" else "linea_base"))].iloc[0]
    filas.append({"Método": nombre,
                  "MAE ventana (kW)": round(ventana_mae, 2),
                  "RMSE ventana (kW)": round(ventana_rmse, 2),
                  "MAE periodo completo (kW)": fila_global["mae_kw"],
                  "RMSE periodo completo (kW)": fila_global["rmse_kw"]})
st.subheader("Métricas")
st.caption("Sólo horas de sol. La ventana es la que ves en el gráfico; el periodo completo viene de datos/metricas.csv.")
st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")

st.subheader("Cómo funciona")
st.markdown("""
1. Tomamos el clima de Medellín (radiación, nubosidad y temperatura) de cada hora.
2. Un modelo de Gradient Boosting aprende cuántos kW produce la planta con ese clima.
3. Para pronosticar a 24, 48 o 72 h usamos un clima pronosticado, con más error cuanto más lejos está el horizonte.
4. Lo comparamos con la línea base "mañana igual que hoy" (la producción de la misma hora, H horas antes).
5. Todo se evalúa en el 20 % final de los días, que el modelo no vio al entrenar, y la producción es simulada.
""")
