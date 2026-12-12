"""
Paso 3: crea la producción MEDIDA a partir de la esperada, inyectando fallas conocidas.

IMPORTANTE: todo es simulado. Como conocemos exactamente dónde pusimos cada falla,
podemos comprobar después si los detectores las encuentran (etiqueta_real).

Fallas inyectadas:
  a) suciedad: pérdida gradual hasta 12 % durante 20 días
  b) sombra parcial: -35 % entre las 15:00 y las 17:00 durante 10 días
  c) inversor caído: producción 0 durante 6 horas en 2 días distintos
  d) sensor trabado: el valor se queda constante durante 8 horas
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RUTA_ENTRADA = RAIZ / "datos" / "produccion_esperada.csv"
RUTA_SALIDA = RAIZ / "datos" / "produccion_medida.csv"

SEMILLA = 43           # semilla distinta a la de la simulación, también fija
RUIDO_MEDICION = 0.02  # ruido normal de medición: ~2 %
UMBRAL_SOL = 50        # W/m²: por encima se considera que hay sol


def inyectar_fallas(esperada: pd.DataFrame) -> pd.DataFrame:
    """Recibe la producción esperada y devuelve la medida con fallas y sus etiquetas."""
    rng = np.random.default_rng(SEMILLA)
    n = len(esperada)

    marca = pd.to_datetime(esperada["marca_tiempo"])
    fecha = marca.dt.normalize()   # solo el día
    hora = marca.dt.hour.to_numpy()
    sol = esperada["irradiancia"].to_numpy() > UMBRAL_SOL

    # Medida "sana": la esperada con un poco de ruido de medición
    medida = esperada["potencia_esperada_kw"].to_numpy() * (1 + rng.normal(0, RUIDO_MEDICION, n))
    medida = np.clip(medida, 0, None)

    # tipo_falla: empieza en "normal" y se marca solo en horas con sol afectadas por una falla
    tipo = np.array(["normal"] * n, dtype=object)

    # a) Suciedad: pérdida que crece día a día, de 0 % a 12 % en 20 días (2025-01-11 a 2025-01-30)
    inicio = pd.Timestamp("2025-01-11")
    en_rango = ((fecha >= inicio) & (fecha <= pd.Timestamp("2025-01-30"))).to_numpy()
    dia_de_suciedad = (fecha - inicio).dt.days.to_numpy()
    perdida = 0.12 * (dia_de_suciedad + 1) / 20
    medida = np.where(en_rango, medida * (1 - perdida), medida)
    tipo[en_rango & sol] = "suciedad"

    # b) Sombra parcial: -35 % solo entre las 15:00 y las 17:00 (horas 15 y 16), 10 días
    en_rango = ((fecha >= pd.Timestamp("2025-02-05")) & (fecha <= pd.Timestamp("2025-02-14"))).to_numpy()
    franja = en_rango & (hora >= 15) & (hora < 17)
    medida = np.where(franja, medida * 0.65, medida)
    tipo[franja & sol] = "sombra"

    # c) Inversor caído: producción 0 durante 6 horas en dos días distintos
    caida_1 = (fecha == pd.Timestamp("2025-02-25")).to_numpy() & (hora >= 9) & (hora < 15)
    caida_2 = (fecha == pd.Timestamp("2025-03-12")).to_numpy() & (hora >= 10) & (hora < 16)
    caida = caida_1 | caida_2
    medida = np.where(caida, 0.0, medida)
    tipo[caida & sol] = "inversor"

    # d) Sensor trabado: durante 8 horas (08:00 a 15:59) el valor se queda igual al de las 08:00
    dia_sensor = (fecha == pd.Timestamp("2025-03-20")).to_numpy()
    trabado = dia_sensor & (hora >= 8) & (hora < 16)
    indice_8am = np.where(dia_sensor & (hora == 8))[0][0]
    valor_trabado = medida[indice_8am]
    medida = np.where(trabado, valor_trabado, medida)
    tipo[trabado & sol] = "sensor"

    return pd.DataFrame({
        "marca_tiempo": esperada["marca_tiempo"],
        "irradiancia": esperada["irradiancia"],
        "potencia_esperada_kw": esperada["potencia_esperada_kw"],
        "potencia_medida_kw": np.round(medida, 3),
        "etiqueta_real": (tipo != "normal").astype(int),
        "tipo_falla": tipo,
    })


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    esperada = pd.read_csv(RUTA_ENTRADA)
    medida = inyectar_fallas(esperada)
    medida.to_csv(RUTA_SALIDA, index=False)

    print(f"Filas guardadas: {len(medida)} -> {RUTA_SALIDA}")
    print(f"Horas con sol: {(esperada['irradiancia'] > UMBRAL_SOL).sum()}")
    print("\nHoras con sol afectadas por falla, por tipo:")
    print(medida.loc[medida["etiqueta_real"] == 1, "tipo_falla"].value_counts().to_string())
    print("\nFilas por tipo_falla (incluye normal y horas de noche de cada ventana):")
    print(medida["tipo_falla"].value_counts().to_string())
