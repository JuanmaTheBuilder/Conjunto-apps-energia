"""Paso 4: modelo de pronóstico de producción + línea base + pronóstico simulado.

Idea general:
  - El modelo aprende: "con este clima en esta hora, la planta produce X kW".
  - Para pronosticar a 24/48/72 h, en vez de usar el clima real le damos un
    clima PRONOSTICADO (el real con ruido), y el ruido crece con el horizonte.
  - Línea base "mañana igual que hoy": la producción de la misma hora,
    H horas antes (producción real observada).

Entrada: datos/clima.csv y datos/produccion.csv
Salida:  datos/predicciones.csv (sólo del periodo de prueba) y datos/modelo.joblib
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor

from config import DATOS, SEMILLA

FEATURES = ["radiacion_global", "radiacion_directa", "radiacion_difusa",
            "nubosidad", "temperatura", "hora_sin", "hora_cos", "dia_anio"]
HORIZONTES = [24, 48, 72]
# Ruido del pronóstico por horizonte: (radiación en %, nubosidad en puntos, temperatura en °C)
RUIDO = {24: (0.10, 8, 0.5), 48: (0.20, 15, 1.0), 72: (0.30, 22, 1.5)}


def agregar_caracteristicas(df):
    """Añade hora del día codificada en seno/coseno (para que 23 h y 0 h queden cerca) y día del año."""
    df = df.copy()
    hora = df["fecha_hora"].dt.hour + df["fecha_hora"].dt.minute / 60
    df["hora_sin"] = np.sin(2 * np.pi * hora / 24)
    df["hora_cos"] = np.cos(2 * np.pi * hora / 24)
    df["dia_anio"] = df["fecha_hora"].dt.day_of_year
    return df


def clima_pronosticado(test, horizonte):
    """Clima de prueba con error simulado: más ruido cuanto más lejos el horizonte."""
    sigma_rad, sigma_nub, sigma_temp = RUIDO[horizonte]
    rng = np.random.default_rng(SEMILLA + horizonte)  # semilla fija por horizonte
    n = len(test)
    out = test.copy()
    # Un mismo factor para las tres radiaciones (si el pronóstico se equivoca de nubes, se equivoca en todo)
    factor = np.clip(1 + rng.normal(0, sigma_rad, n), 0, None)
    for col in ["radiacion_global", "radiacion_directa", "radiacion_difusa"]:
        out[col] = test[col] * factor
    out["nubosidad"] = np.clip(test["nubosidad"] + rng.normal(0, sigma_nub, n), 0, 100)
    out["temperatura"] = test["temperatura"] + rng.normal(0, sigma_temp, n)
    return out


if __name__ == "__main__":
    clima = pd.read_csv(DATOS / "clima.csv", parse_dates=["fecha_hora"])
    produccion = pd.read_csv(DATOS / "produccion.csv", parse_dates=["fecha_hora"])
    df = clima.merge(produccion, on="fecha_hora", how="inner").sort_values("fecha_hora")
    df = df.reset_index(drop=True)
    df = agregar_caracteristicas(df)

    # División por TIEMPO: los primeros 80 % de los días para entrenar, el 20 % final para evaluar
    dias = np.sort(df["fecha_hora"].dt.normalize().unique())
    n_train = int(0.8 * len(dias))
    corte = dias[n_train]
    es_train = df["fecha_hora"].dt.normalize() < corte
    train, test = df[es_train], df[~es_train].copy()
    print(f"Días totales: {len(dias)} | entrenamiento: {n_train} días ({len(train)} h)")
    print(f"Prueba: {len(dias) - n_train} días ({len(test)} h), desde "
          f"{pd.Timestamp(corte).date()} hasta {pd.Timestamp(dias[-1]).date()}")

    modelo = GradientBoostingRegressor(n_estimators=300, max_depth=3,
                                       learning_rate=0.05, random_state=SEMILLA)
    modelo.fit(train[FEATURES], train["potencia_kw"])
    joblib.dump(modelo, DATOS / "modelo.joblib")

    # Salida base: el modelo con clima REAL (referencia "pronóstico perfecto")
    salida = pd.DataFrame({
        "fecha_hora": test["fecha_hora"].to_numpy(),
        "real_kw": test["potencia_kw"].to_numpy(),
        "pred_perfecto": np.clip(modelo.predict(test[FEATURES]), 0, None),
        "nubosidad": test["nubosidad"].to_numpy(),
        "radiacion_global": test["radiacion_global"].to_numpy(),
    })

    # Pronóstico a 24, 48 y 72 h: clima con ruido creciente + línea base "misma hora, H horas antes"
    for h in HORIZONTES:
        pron = clima_pronosticado(test, h)
        salida[f"pred_{h}"] = np.clip(modelo.predict(pron[FEATURES]), 0, None)
        # shift(h) sobre la serie horaria completa: la producción observada H horas antes
        salida[f"base_{h}"] = df["potencia_kw"].shift(h).loc[test.index].to_numpy()

    salida.to_csv(DATOS / "predicciones.csv", index=False)
    print("Pronósticos guardados:", ", ".join(c for c in salida.columns if c.startswith(("pred_", "base_"))))
    print(f"Archivo: {DATOS / 'predicciones.csv'}  |  modelo: {DATOS / 'modelo.joblib'}")
