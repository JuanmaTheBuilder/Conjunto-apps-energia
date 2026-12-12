"""Constantes del proyecto: ubicación de la planta, periodo y semilla.

Todos los scripts leen los datos desde aquí para no repetir números.
"""
from pathlib import Path

# Carpetas del proyecto (se calculan a partir de la ubicación de este archivo)
RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
RESULTADOS = RAIZ / "resultados"

# Planta (simulada) en Medellín
LAT = 6.25
LON = -75.57
ALTITUD = 1495          # metros sobre el nivel del mar
ZONA = "America/Bogota"
POTENCIA_KW = 100       # potencia nominal del inversor / planta
INCLINACION = 10        # grados de inclinación de los paneles
ORIENTACION = 180       # azimut: paneles mirando al sur

# Periodo de datos de clima (1 año fijo, para que sea reproducible)
INICIO = "2025-12-01"
FIN = "2026-11-30"

# Semilla fija para todo lo aleatorio (clima sintético, ruido, modelo)
SEMILLA = 42
