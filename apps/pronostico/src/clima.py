"""Paso 2: obtener el clima horario de Medellín durante 1 año.

Intenta descargar el historial de Open-Meteo (sin cuenta). Si no hay red,
genera un clima sintético y reproducible a partir del cielo despejado de pvlib.
Guarda el resultado en datos/clima.csv y anota la fuente en datos/fuente_clima.txt.

Uso:
    python src/clima.py               # intenta Open-Meteo y, si falla, sintético
    python src/clima.py --sintetico   # fuerza el clima sintético (para pruebas)
"""
import sys

import numpy as np
import pandas as pd
import pvlib
import requests

from config import (ALTITUD, DATOS, FIN, INICIO, LAT, LON, SEMILLA, ZONA)

URL_OPEN_METEO = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES_OPEN_METEO = ["shortwave_radiation", "direct_radiation",
                        "diffuse_radiation", "cloud_cover", "temperature_2m"]


def descargar_open_meteo():
    """Descarga el historial horario de Open-Meteo y lo devuelve como DataFrame."""
    params = {
        "latitude": LAT,
        "longitude": LON,
        "start_date": INICIO,
        "end_date": FIN,
        "hourly": ",".join(VARIABLES_OPEN_METEO),
        "timezone": ZONA,
    }
    respuesta = requests.get(URL_OPEN_METEO, params=params, timeout=60)
    respuesta.raise_for_status()  # lanza error si el servidor responde mal
    horas = respuesta.json()["hourly"]

    df = pd.DataFrame(horas).rename(columns={
        "time": "fecha_hora",
        "shortwave_radiation": "radiacion_global",
        "direct_radiation": "radiacion_directa",
        "diffuse_radiation": "radiacion_difusa",
        "cloud_cover": "nubosidad",
        "temperature_2m": "temperatura",
    })
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])  # hora local (Bogotá)
    return df


def generar_sintetico():
    """Clima sintético reproducible: cielo despejado de pvlib x factor de nubosidad."""
    rng = np.random.default_rng(SEMILLA)

    # 1 fila por hora durante todo el periodo, en hora local de Bogotá
    horas = pd.date_range(INICIO, pd.Timestamp(FIN) + pd.Timedelta(hours=23),
                          freq="h", tz=ZONA)

    # Cielo despejado (modelo Ineichen de pvlib, con altitud de la planta)
    ubicacion = pvlib.location.Location(LAT, LON, tz=ZONA, altitude=ALTITUD)
    despejado = ubicacion.get_clearsky(horas, model="ineichen")

    # Factor de cielo despejado: uno distinto cada día (0.2 a 1.0)...
    n_dias = len(pd.unique(horas.normalize()))
    factor_dia = rng.uniform(0.2, 1.0, n_dias)
    dia_de_cada_hora = pd.factorize(horas.normalize())[0]
    # ...y una variación propia de cada hora (+/- 0.1), acotada entre 0.1 y 1.0
    factor = np.clip(factor_dia[dia_de_cada_hora] + rng.normal(0, 0.1, len(horas)),
                     0.1, 1.0)

    # Radiación: el cielo despejado multiplicado por el factor
    radiacion_global = despejado["ghi"].to_numpy() * factor
    radiacion_difusa = despejado["dhi"].to_numpy() * factor
    radiacion_directa = np.clip(radiacion_global - radiacion_difusa, 0, None)

    # Nubosidad: más factor de cielo despejado = menos nubes
    nubosidad = np.clip((1 - factor) * 100, 0, 100)

    # Temperatura con ciclo diario: mínima ~3 h, máxima ~15 h (rango ~17-27 °C)
    hora_del_dia = horas.hour.to_numpy()
    temperatura = (22 + 4.5 * np.sin(2 * np.pi * (hora_del_dia - 9) / 24)
                   + rng.normal(0, 0.5, len(horas)))

    return pd.DataFrame({
        "fecha_hora": horas.tz_localize(None),  # guardamos hora local sin zona
        "radiacion_global": radiacion_global,
        "radiacion_directa": radiacion_directa,
        "radiacion_difusa": radiacion_difusa,
        "nubosidad": nubosidad,
        "temperatura": temperatura,
    })


if __name__ == "__main__":
    DATOS.mkdir(exist_ok=True)
    forzar_sintetico = "--sintetico" in sys.argv

    fuente = None
    df = None
    if not forzar_sintetico:
        try:
            df = descargar_open_meteo()
            fuente = "open-meteo"
        except Exception as error:  # red caída, DNS, timeout, HTTP 4xx/5xx...
            print(f"No se pudo descargar de Open-Meteo: {type(error).__name__}: {error}")
    if df is None:
        print("Usando clima SINTÉTICO (semilla fija).")
        df = generar_sintetico()
        fuente = "sintetico"

    nulos = int(df.isna().sum().sum())
    df = df.ffill().bfill()  # rellena huecos sueltos con el valor anterior
    df.to_csv(DATOS / "clima.csv", index=False)
    (DATOS / "fuente_clima.txt").write_text(
        f"{fuente}\nperiodo: {INICIO} a {FIN}\n", encoding="utf-8")

    print(f"Fuente del clima: {fuente}")
    print(f"Filas: {len(df)} | huecos rellenados: {nulos}")
    print(df.describe().round(1).to_string())
    print(f"Guardado en {DATOS / 'clima.csv'}")
