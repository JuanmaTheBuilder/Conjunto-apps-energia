"""Paso 5: evaluación honesta del modelo frente a la línea base.

- MAE y RMSE por horizonte (24, 48, 72 h), sólo en horas de sol.
- Error por franja: horas despejadas (nubosidad < 40 %) vs nubladas (>= 70 %).
- Gráficos en resultados/ y tabla en datos/metricas.csv.

Entrada: datos/predicciones.csv y datos/modelo.joblib
"""
import joblib
import matplotlib

matplotlib.use("Agg")  # guarda imágenes sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import DATOS, RESULTADOS
from modelo import FEATURES, HORIZONTES


def mae(real, pred):
    return float(np.mean(np.abs(real - pred)))


def rmse(real, pred):
    return float(np.sqrt(np.mean((real - pred) ** 2)))


if __name__ == "__main__":
    RESULTADOS.mkdir(exist_ok=True)
    df = pd.read_csv(DATOS / "predicciones.csv", parse_dates=["fecha_hora"])

    # Solo horas de sol: de noche todo es 0 y las métricas quedarían infladas
    dia = df[df["radiacion_global"] > 0]
    despejado = dia[dia["nubosidad"] < 40]
    nublado = dia[dia["nubosidad"] >= 70]
    print(f"Horas de sol evaluadas: {len(dia)} | despejadas: {len(despejado)} | nubladas: {len(nublado)}")

    # Tabla de métricas por horizonte y método
    filas = []
    # Referencia: el modelo con clima REAL (sin error de pronóstico)
    filas.append({"horizonte_h": 0, "metodo": "modelo_clima_real",
                  "mae_kw": mae(dia.real_kw, dia.pred_perfecto),
                  "rmse_kw": rmse(dia.real_kw, dia.pred_perfecto),
                  "mae_despejado_kw": mae(despejado.real_kw, despejado.pred_perfecto),
                  "mae_nublado_kw": mae(nublado.real_kw, nublado.pred_perfecto)})
    for h in HORIZONTES:
        for metodo, col in [("modelo", f"pred_{h}"), ("linea_base", f"base_{h}")]:
            assert dia[col].notna().all(), f"faltan valores en {col}"
            filas.append({"horizonte_h": h, "metodo": metodo,
                          "mae_kw": mae(dia.real_kw, dia[col]),
                          "rmse_kw": rmse(dia.real_kw, dia[col]),
                          "mae_despejado_kw": mae(despejado.real_kw, despejado[col]),
                          "mae_nublado_kw": mae(nublado.real_kw, nublado[col])})
    metricas = pd.DataFrame(filas).round(3)
    metricas.to_csv(DATOS / "metricas.csv", index=False)
    print("\nMétricas (kW):")
    print(metricas.to_string(index=False))

    # Veredicto: dónde gana el modelo y dónde no
    print("\nVeredicto (modelo vs línea base, MAE menor = mejor):")
    for h in HORIZONTES:
        m = metricas[(metricas.horizonte_h == h) & (metricas.metodo == "modelo")].iloc[0]
        b = metricas[(metricas.horizonte_h == h) & (metricas.metodo == "linea_base")].iloc[0]
        for franja, cm, cb in [("todas las horas de sol", "mae_kw", "mae_kw"),
                               ("despejadas", "mae_despejado_kw", "mae_despejado_kw"),
                               ("nubladas", "mae_nublado_kw", "mae_nublado_kw")]:
            ganador = "MODELO" if m[cm] < b[cb] else "LÍNEA BASE"
            print(f"  {h} h, {franja:<22} modelo {m[cm]:.3f} | base {b[cb]:.3f} -> gana {ganador}")

    # Gráfico 1: real vs pronóstico de 3 días (primeras 72 h del periodo de prueba)
    primeras = df.head(72)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(primeras.fecha_hora, primeras.real_kw, color="black", label="Real (simulada)")
    ax.plot(primeras.fecha_hora, primeras.pred_24, color="tab:blue", label="Pronóstico modelo (24 h)")
    ax.plot(primeras.fecha_hora, primeras.base_24, color="tab:orange", linestyle="--",
            label="Línea base (día anterior)")
    ax.set_title("Real vs pronóstico a 24 h: 3 días del periodo de prueba")
    ax.set_ylabel("Potencia (kW)")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(RESULTADOS / "real_vs_pronostico.png", dpi=120)
    plt.close(fig)

    # Gráfico 2: error (MAE) por horizonte, modelo frente a línea base
    x = np.arange(len(HORIZONTES))
    mae_modelo = [metricas[(metricas.horizonte_h == h) & (metricas.metodo == "modelo")].mae_kw.iloc[0] for h in HORIZONTES]
    mae_base = [metricas[(metricas.horizonte_h == h) & (metricas.metodo == "linea_base")].mae_kw.iloc[0] for h in HORIZONTES]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - 0.2, mae_modelo, 0.4, label="Modelo", color="tab:blue")
    ax.bar(x + 0.2, mae_base, 0.4, label="Línea base", color="tab:orange")
    ax.set_xticks(x, [f"{h} h" for h in HORIZONTES])
    ax.set_ylabel("MAE (kW)")
    ax.set_title("Error por horizonte (sólo horas de sol)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTADOS / "error_por_horizonte.png", dpi=120)
    plt.close(fig)

    # Gráfico 3: importancia de cada característica en el modelo
    modelo = joblib.load(DATOS / "modelo.joblib")
    importancia = pd.Series(modelo.feature_importances_, index=FEATURES).sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    importancia.plot.barh(ax=ax, color="tab:green")
    ax.set_title("Importancia de cada característica")
    ax.set_xlabel("Importancia relativa")
    fig.tight_layout()
    fig.savefig(RESULTADOS / "importancia.png", dpi=120)
    plt.close(fig)

    print("\nImportancia de características:")
    print(importancia.sort_values(ascending=False).round(3).to_string())
    print(f"\nGráficos en {RESULTADOS} y tabla en {DATOS / 'metricas.csv'}")
