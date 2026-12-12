"""
Paso 2: simulación de la producción esperada de una planta solar de 100 kW.

IMPORTANTE: los datos son SIMULADOS. No provienen de ninguna planta real.

Qué hace:
1. Usa pvlib para calcular la irradiancia de cielo despejado en Medellín, hora a hora.
2. Multiplica cada día por un factor de nubosidad aleatorio (fijo con semilla).
3. Calcula temperatura y potencia con una fórmula sencilla.
4. Guarda el resultado en datos/produccion_esperada.csv.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pvlib

# Rutas: se calculan desde la ubicación de este archivo para poder ejecutarlo desde cualquier carpeta.
RAIZ = Path(__file__).resolve().parent.parent
RUTA_SALIDA = RAIZ / "datos" / "produccion_esperada.csv"

# Parámetros de la planta y del sitio
LATITUD = 6.25
LONGITUD = -75.57
ALTITUD_M = 1495
ZONA_HORARIA = "America/Bogota"
POTENCIA_NOMINAL_KW = 100.0
DIAS = 90
SEMILLA = 42  # semilla fija: el resultado siempre es el mismo


def simular_produccion_esperada() -> pd.DataFrame:
    """Devuelve un DataFrame horario con irradiancia, temperatura y potencia esperada."""
    rng = np.random.default_rng(SEMILLA)

    # 1) Serie de tiempo horaria: 90 días completos
    tiempos = pd.date_range("2025-01-01", periods=DIAS * 24, freq="h", tz=ZONA_HORARIA)

    # 2) Irradiancia de cielo despejado (GHI) con el modelo Ineichen de pvlib
    sitio = pvlib.location.Location(LATITUD, LONGITUD, tz=ZONA_HORARIA, altitude=ALTITUD_M)
    cielo_despejado = sitio.get_clearsky(tiempos)["ghi"].to_numpy()

    # 3) Factor de nubosidad: un valor aleatorio por día (entre 45 % y 100 % del cielo despejado)
    factor_por_dia = rng.uniform(0.45, 1.0, size=DIAS)
    factor_horas = np.repeat(factor_por_dia, 24)

    # Irradiancia real simulada, con un pequeño ruido (~1 %) de medición
    irradiancia = cielo_despejado * factor_horas
    irradiancia = irradiancia * (1 + rng.normal(0, 0.01, size=irradiancia.size))
    irradiancia = np.clip(irradiancia, 0, None)

    # 4) Temperatura: ambiente con forma senoidal diurna (más calor al mediodía) + ruido pequeño
    hora = tiempos.hour + tiempos.minute / 60
    forma_diurna = np.clip(np.sin(np.pi * (hora - 6) / 12), 0, None)  # 0 de noche, 1 al mediodía
    temp_ambiente = 17 + 8 * forma_diurna + rng.normal(0, 0.5, size=len(tiempos))
    # Temperatura del módulo: sube con la irradiancia (aprox. 25 °C por cada 800 W/m²)
    temp_modulo = temp_ambiente + irradiancia / 800 * 25

    # 5) Potencia esperada: proporcional a la irradiancia, con pérdida de 0,4 % por cada °C sobre 25 °C
    potencia = POTENCIA_NOMINAL_KW * (irradiancia / 1000) * (1 - 0.004 * (temp_modulo - 25))
    potencia = np.clip(potencia, 0, POTENCIA_NOMINAL_KW)

    return pd.DataFrame({
        "marca_tiempo": tiempos.strftime("%Y-%m-%d %H:%M:%S"),
        "irradiancia": np.round(irradiancia, 2),
        "temperatura": np.round(temp_ambiente, 2),
        "potencia_esperada_kw": np.round(potencia, 3),
    })


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # para que los acentos se vean bien en Windows
    RUTA_SALIDA.parent.mkdir(exist_ok=True)
    df = simular_produccion_esperada()
    df.to_csv(RUTA_SALIDA, index=False)

    # Comprobaciones rápidas para verificar que todo tiene sentido
    print(f"Filas guardadas: {len(df)} -> {RUTA_SALIDA}")
    print(df.head(3).to_string(index=False))
    print(f"Potencia máxima: {df['potencia_esperada_kw'].max():.2f} kW (nominal {POTENCIA_NOMINAL_KW} kW)")
    energia_diaria = df["potencia_esperada_kw"].sum() / DIAS  # cada fila es 1 hora -> kWh
    print(f"Energía promedio por día: {energia_diaria:.1f} kWh")
