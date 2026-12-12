"""
Paso 5: compara las predicciones con la etiqueta_real y calcula precisión, recall y F1.

- Global: todas las horas con sol, para cada método.
- Por tipo de falla: horas normales + horas de ese tipo. Así la precisión tiene sentido
  (si solo miráramos las horas de la falla, no habría falsos positivos que medir).

Definiciones:
  precisión = de lo que el método marcó como anomalía, cuánto era realmente anomalía
  recall    = de las anomalías reales, cuántas encontró el método
  F1        = promedio armónico de precisión y recall (equilibrio entre ambos)
"""

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score

RAIZ = Path(__file__).resolve().parent.parent
RUTA_ENTRADA = RAIZ / "datos" / "predicciones.csv"
RUTA_SALIDA = RAIZ / "datos" / "metricas.csv"

UMBRAL_SOL = 50
METODOS = {"Residuo (A)": "pred_residuo", "Isolation Forest (B)": "pred_iforest"}
TIPOS_FALLA = ["suciedad", "sombra", "inversor", "sensor"]


def calcular_metricas(y_real, y_pred) -> dict:
    """Devuelve precisión, recall, F1 y el conteo de aciertos y errores."""
    return {
        "precision": precision_score(y_real, y_pred, zero_division=0),
        "recall": recall_score(y_real, y_pred, zero_division=0),
        "f1": f1_score(y_real, y_pred, zero_division=0),
        "verdaderos_positivos": int(((y_real == 1) & (y_pred == 1)).sum()),
        "falsos_positivos": int(((y_real == 0) & (y_pred == 1)).sum()),
        "falsos_negativos": int(((y_real == 1) & (y_pred == 0)).sum()),
    }


def evaluar(df: pd.DataFrame) -> pd.DataFrame:
    """Construye la tabla de métricas: un renglón por método y por subconjunto."""
    con_sol = df[df["irradiancia"] > UMBRAL_SOL]
    filas = []

    for nombre_metodo, columna in METODOS.items():
        # Global: todas las horas con sol
        m = calcular_metricas(con_sol["etiqueta_real"], con_sol[columna])
        filas.append({"metodo": nombre_metodo, "subconjunto": "global", **m})

        # Por tipo de falla: horas normales + horas de ese tipo
        for tipo in TIPOS_FALLA:
            sub = con_sol[(con_sol["tipo_falla"] == "normal") | (con_sol["tipo_falla"] == tipo)]
            m = calcular_metricas(sub["etiqueta_real"], sub[columna])
            filas.append({"metodo": nombre_metodo, "subconjunto": tipo, **m})

    return pd.DataFrame(filas)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    df = pd.read_csv(RUTA_ENTRADA)
    tabla = evaluar(df)
    tabla.to_csv(RUTA_SALIDA, index=False)

    # Tabla legible: métricas redondeadas a 3 decimales
    print(tabla.round(3).to_string(index=False))
    print(f"\nTabla guardada en {RUTA_SALIDA}")
