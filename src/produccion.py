"""Paso 3: producción SIMULADA de la planta de 100 kW, hora a hora.

No hay planta real. Convertimos la radiación y la temperatura del clima en
potencia con un modelo físico simple de pvlib (panel + inversor) y luego
añadimos un poco de ruido para que la serie no sea perfectamente limpia.

Uso: python src/produccion.py   (necesita datos/clima.csv del paso 2)
"""
import numpy as np
import pandas as pd
import pvlib

from config import (ALTITUD, DATOS, INCLINACION, LAT, LON, ORIENTACION,
                    POTENCIA_KW, SEMILLA, ZONA)

EFICIENCIA_INVERSOR = 0.96   # parte de la energía DC que el inversor pasa a AC
COEF_TEMPERATURA = -0.004    # la potencia baja 0.4 % por cada grado sobre 25 °C
RUIDO = 0.02                 # ruido aleatorio de unos ±2 % (desviación estándar)
VIENTO = 2.0                 # viento constante (m/s) para estimar la temperatura del panel


def simular_produccion(clima):
    """Devuelve un DataFrame con la potencia (kW) y variables intermedias."""
    # Hora local con zona horaria (pvlib necesita saberla para calcular el sol)
    tiempo = pd.DatetimeIndex(clima["fecha_hora"]).tz_localize(ZONA)
    ubicacion = pvlib.location.Location(LAT, LON, tz=ZONA, altitude=ALTITUD)
    sol = ubicacion.get_solarposition(tiempo)  # posición del sol en el cielo
    cenit = pd.Series(sol["apparent_zenith"].to_numpy(), index=tiempo)
    acimut = pd.Series(sol["azimuth"].to_numpy(), index=tiempo)

    ghi = pd.Series(clima["radiacion_global"].to_numpy(), index=tiempo)
    dhi = pd.Series(clima["radiacion_difusa"].to_numpy(), index=tiempo)
    # Open-Meteo da la radiación directa sobre plano horizontal.
    # La pasamos a DNI (de frente al sol) dividiendo por cos(cenit).
    cos_cenit = np.cos(np.radians(cenit)).clip(lower=0.05)
    dni = (pd.Series(clima["radiacion_directa"].to_numpy(), index=tiempo) / cos_cenit).clip(0, 1200)
    dni[cenit > 85] = 0  # sol demasiado bajo u horizonte: sin directa

    # Irradiancia que llega al plano de los paneles (inclinados y orientados al sur)
    poa = pvlib.irradiance.get_total_irradiance(
        surface_tilt=INCLINACION, surface_azimuth=ORIENTACION,
        solar_zenith=cenit, solar_azimuth=acimut,
        dni=dni, ghi=ghi, dhi=dhi)["poa_global"].clip(lower=0).fillna(0)

    # Temperatura de la celda: sube con el sol y baja con el viento
    temp_aire = pd.Series(clima["temperatura"].to_numpy(), index=tiempo)
    temp_celda = pvlib.temperature.faiman(poa, temp_aire, wind_speed=VIENTO)

    # Panel (DC): potencia proporcional a la irradiancia, menos por calor
    pdc = pvlib.pvsystem.pvwatts_dc(poa, temp_celda, pdc0=POTENCIA_KW * 1000,
                                    gamma_pdc=COEF_TEMPERATURA)
    # Inversor (AC): pasa la energía DC a AC con su eficiencia y tope de potencia
    pac = pvlib.inverter.pvwatts(pdc, pdc0=POTENCIA_KW * 1000,
                                 eta_inv_nom=EFICIENCIA_INVERSOR)

    # Ruido pequeño y reproducible; la producción nunca es negativa
    rng = np.random.default_rng(SEMILLA)
    ruido = 1 + rng.normal(0, RUIDO, len(pac))
    potencia = np.clip(pac.to_numpy() / 1000 * ruido, 0, POTENCIA_KW)

    return pd.DataFrame({
        "fecha_hora": clima["fecha_hora"].to_numpy(),
        "potencia_kw": np.round(potencia, 3),
        # variables intermedias, solo para revisar el resultado
        "irradiancia_plano": poa.to_numpy(),
        "temperatura_aire": temp_aire.to_numpy(),
    })


if __name__ == "__main__":
    clima = pd.read_csv(DATOS / "clima.csv", parse_dates=["fecha_hora"])
    res = simular_produccion(clima)
    res[["fecha_hora", "potencia_kw"]].to_csv(DATOS / "produccion.csv", index=False)

    de_dia = res[res["irradiancia_plano"] > 0]
    print(f"Potencia máxima: {res['potencia_kw'].max():.1f} kW (tope: {POTENCIA_KW} kW)")
    print(f"Potencia media: {res['potencia_kw'].mean():.2f} kW")
    print(f"Horas con potencia > 0: {(res['potencia_kw'] > 0).sum()} de {len(res)}")
    print(f"Energía media por día: {res['potencia_kw'].sum() / 365:.0f} kWh")
    print("Correlación con la potencia (solo horas de sol):")
    print(f"  irradiancia en el plano de los paneles: "
          f"{de_dia['potencia_kw'].corr(de_dia['irradiancia_plano']):.3f}")
    print(f"  temperatura del aire:                   "
          f"{de_dia['potencia_kw'].corr(de_dia['temperatura_aire']):.3f}")
    print(f"Guardado en {DATOS / 'produccion.csv'}")
