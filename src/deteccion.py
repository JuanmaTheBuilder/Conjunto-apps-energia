"""
Paso 4: dos métodos para detectar anomalías, usando solo la producción medida y la esperada.

Método A (residuo): compara medida vs esperada y marca anomalía si la diferencia
relativa supera un umbral.

Método B (Isolation Forest): algoritmo de scikit-learn que aprende qué combinaciones
de residuo, hora e irradiancia son "raras" y las marca.

Solo se analizan las horas con sol (irradiancia > 50 W/m²). De noche la predicción es 0.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

RAIZ = Path(__file__).resolve().parent.parent
RUTA_ENTRADA = RAIZ / "datos" / "produccion_medida.csv"
RUTA_SALIDA = RAIZ / "datos" / "predicciones.csv"

UMBRAL_SOL = 50            # W/m²
FACTOR_SIGMA = 5           # el umbral es 5 desviaciones del ruido normal
PROPORCION_ANOMALIAS = 0.10  # supuesto para Isolation Forest: ~10 % de horas con sol son anómalas
SEMILLA = 42


def agregar_residuo(df: pd.DataFrame) -> pd.DataFrame:
    """Añade la columna residuo_rel = (medida - esperada) / esperada, solo en horas con sol."""
    df = df.copy()
    sol = df["irradiancia"] > UMBRAL_SOL
    residuo_kw = df["potencia_medida_kw"] - df["potencia_esperada_kw"]
    # Dividimos solo donde hay producción esperada (evita dividir por 0 de noche)
    denominador = df["potencia_esperada_kw"].where(sol & (df["potencia_esperada_kw"] > 0))
    df["residuo_rel"] = (residuo_kw / denominador).fillna(0.0)
    return df


def calibrar_umbral(df: pd.DataFrame) -> float:
    """
    Calcula el umbral a partir del ruido de las horas NORMALES (sin falla).
    El ruido normal tiene una desviación estándar sigma; el umbral es FACTOR_SIGMA * sigma.
    Con 5 sigma, casi ningún valor normal lo supera (falsas alarmas casi nulas).
    """
    normales = df[(df["etiqueta_real"] == 0) & (df["irradiancia"] > UMBRAL_SOL)]
    sigma = normales["residuo_rel"].std()
    return FACTOR_SIGMA * sigma


def detectar_residuo(df: pd.DataFrame, umbral: float) -> np.ndarray:
    """Método A: 1 si el residuo relativo absoluto supera el umbral, solo con sol."""
    sol = (df["irradiancia"] > UMBRAL_SOL).to_numpy()
    return (sol & (df["residuo_rel"].abs().to_numpy() > umbral)).astype(int)


def detectar_isolation_forest(df: pd.DataFrame) -> np.ndarray:
    """Método B: Isolation Forest sobre residuo, hora del día e irradiancia (solo horas con sol)."""
    sol = (df["irradiancia"] > UMBRAL_SOL).to_numpy()
    hora = pd.to_datetime(df["marca_tiempo"]).dt.hour.to_numpy()
    X = np.column_stack([df["residuo_rel"].to_numpy(), hora, df["irradiancia"].to_numpy()])

    modelo = IsolationForest(contamination=PROPORCION_ANOMALIAS, random_state=SEMILLA)
    modelo.fit(X[sol])
    # sklearn devuelve -1 para anomalía y 1 para normal; lo pasamos a 1 = anomalía
    pred_sol = (modelo.predict(X[sol]) == -1).astype(int)

    pred = np.zeros(len(df), dtype=int)
    pred[sol] = pred_sol
    return pred


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    df = pd.read_csv(RUTA_ENTRADA)
    df = agregar_residuo(df)

    # Método A: umbral y comprobación de falsas alarmas
    umbral = calibrar_umbral(df)
    sol_normal = df[(df["etiqueta_real"] == 0) & (df["irradiancia"] > UMBRAL_SOL)]
    falsas_alarmas = (sol_normal["residuo_rel"].abs() > umbral).sum()
    print(f"Desviación del ruido normal (sigma): {umbral / FACTOR_SIGMA:.4f}")
    print(f"Umbral del método A = {FACTOR_SIGMA} x sigma = {umbral:.4f} ({umbral * 100:.1f} %)")
    print(f"Percentil 99,9 del |residuo| en horas normales: {sol_normal['residuo_rel'].abs().quantile(0.999) * 100:.1f} %")
    print(f"Horas normales con sol que superan el umbral (falsas alarmas): {falsas_alarmas} de {len(sol_normal)}")

    df["pred_residuo"] = detectar_residuo(df, umbral)
    df["pred_iforest"] = detectar_isolation_forest(df)

    # Guardamos todo lo necesario para evaluar y para la app
    columnas = ["marca_tiempo", "irradiancia", "potencia_esperada_kw", "potencia_medida_kw",
                "residuo_rel", "etiqueta_real", "tipo_falla", "pred_residuo", "pred_iforest"]
    df[columnas].to_csv(RUTA_SALIDA, index=False)

    print(f"\nFilas guardadas: {len(df)} -> {RUTA_SALIDA}")
    print(f"Horas marcadas por el método A (residuo): {df['pred_residuo'].sum()}")
    print(f"Horas marcadas por el método B (Isolation Forest): {df['pred_iforest'].sum()}")
