# Pronóstico de generación fotovoltaica a 24-72 h

Prototipo que pronostica cuánta energía producirá una planta solar de **100 kW en Medellín** en las próximas 24, 48 y 72 horas, a partir del pronóstico del clima.

> **Aviso importante:** no hay una planta real. **La producción es simulada** con un modelo físico de pvlib. Los datos de clima sí son reales (Open-Meteo), pero la potencia que se pronostica sale de la simulación. Ver [Limitaciones](#limitaciones).

## Qué problema resuelve

La energía solar varía con las nubes, la hora del día y la temperatura. Un operador de red o de una planta necesita saber con anticipación cuánta energía entrará al sistema para planear respaldo, despacho y compra de energía. Este proyecto muestra cómo un modelo sencillo, entrenado con datos de clima, puede estimar esa producción y cuánto error tiene frente a la regla más simple de todas: "mañana será igual que hoy".

## Cómo funciona

1. **Clima:** se usa un año de datos horarios de Medellín (radiación, nubosidad y temperatura) desde Open-Meteo.
2. **Producción simulada:** pvlib calcula la potencia del panel y del inversor hora a hora a partir de la radiación y la temperatura, con un poco de ruido.
3. **Modelo:** un `GradientBoostingRegressor` aprende la relación entre el clima de cada hora y la producción.
4. **Pronóstico:** para 24, 48 y 72 h se le da al modelo un clima pronosticado, es decir, el real con un error que crece con el horizonte.
5. **Comparación:** se compara con la línea base "mañana igual que hoy" (la producción de la misma hora, H horas antes).

La división entre entrenamiento y prueba es **por tiempo**: los primeros 80 % de los días sirven para entrenar y el 20 % final para evaluar. No se mezclan al azar porque en una serie de tiempo eso dejaría que el modelo "viera el futuro" durante el entrenamiento y los resultados saldrían demasiado optimistas.

## Estructura

```
datos/        clima.csv, produccion.csv, predicciones.csv, metricas.csv, fuente_clima.txt, modelo.joblib
resultados/   real_vs_pronostico.png, error_por_horizonte.png, importancia.png
src/          config.py (ubicación y constantes), clima.py, produccion.py, modelo.py, evaluacion.py
app.py        aplicación Streamlit
requirements.txt
```

## Cómo correrlo

Requiere Python 3.11 o superior (probado con 3.12).

```bash
# 1. Crear y activar el entorno virtual (Windows PowerShell)
py -3.12 -m venv .venv
.venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar los pasos en orden (cada uno crea los archivos del siguiente)
python src/clima.py        # descarga el clima (o genera el sintético si no hay red)
python src/produccion.py   # simula la producción de la planta
python src/modelo.py       # entrena el modelo y genera los pronósticos
python src/evaluacion.py   # calcula métricas y gráficos

# 4. Abrir la aplicación
streamlit run app.py
```

## Fuente de datos del clima

Se usó la **descarga real de Open-Meteo** (API de archivo histórico, sin cuenta): 8 760 horas, del 1 de diciembre de 2025 al 30 de noviembre de 2026, en hora de Bogotá, con las variables `shortwave_radiation`, `direct_radiation`, `diffuse_radiation`, `cloud_cover` y `temperature_2m`. Ningún valor faltó.

El script también incluye un respaldo: si no hay red, genera un clima **sintético** y reproducible (semilla 42) con el cielo despejado de pvlib, multiplicado por un factor de nubosidad que cambia cada día y cada hora. Ese camino se probó, pero **los resultados de este README usan el clima real**. La fuente queda registrada en `datos/fuente_clima.txt`.

## Resultados

Métricas de `datos/metricas.csv`, calculadas sólo en horas de sol. Unidades: kW.

| Horizonte | Método | MAE | RMSE | MAE despejado | MAE nublado |
|---|---|---:|---:|---:|---:|
| 0 h (referencia: clima real) | modelo | 1.068 | 1.475 | 1.839 | 0.967 |
| 24 h | **modelo** | **3.015** | **4.234** | 4.188 | **2.747** |
| 24 h | línea base | 10.053 | 14.871 | 12.855 | 9.885 |
| 48 h | **modelo** | **5.231** | **7.559** | 6.963 | **4.876** |
| 48 h | línea base | 10.605 | 15.930 | 11.077 | 10.221 |
| 72 h | **modelo** | **7.792** | **11.570** | 11.091 | **7.165** |
| 72 h | línea base | 9.662 | 14.434 | **8.294** | 9.254 |

Las horas evaluadas son 910 (de sol). De ellas, **sólo 54 son despejadas** (nubosidad < 40 %) y 755 nubladas (≥ 70 %). Con tan pocas horas despejadas, las cifras de esa columna son poco firmes.

**Qué dicen los resultados:**

- El modelo supera a la línea base en el MAE total a 24, 48 y 72 h, y en las horas nubladas a los tres horizontes.
- El modelo **no** gana en horas despejadas a 72 h (11.09 frente a 8.29 kW). Con sólo 54 horas despejadas no se puede afirmar que la línea base sea mejor en general; es una señal a vigilar, no una conclusión.
- El error del modelo sube de 1.1 kW (clima real) a 3.0, 5.2 y 7.8 kW al aumentar el horizonte: casi todo el error viene del pronóstico del clima, no del modelo.
- La irradiancia (`radiacion_global`) tiene el 98 % de la importancia dentro del modelo (es la variable que más usa para predecir).

**Gráficos:**

![Real vs pronóstico](resultados/real_vs_pronostico.png)
![Error por horizonte](resultados/error_por_horizonte.png)
![Importancia de características](resultados/importancia.png)

## Limitaciones

- **La producción es simulada.** Sale de un modelo físico de pvlib (panel de 100 kWp, pérdidas por temperatura, inversor con 96 % de eficiencia, tope de 100 kW) más un ruido de ±2 %. No es una medición de ninguna planta.
- **El clima es histórico, no un pronóstico real.** Los datos de Open-Meteo son de archivo (reanálisis), no el pronóstico que se habría publicado en cada momento. El pronóstico de 24-72 h se simula sumando ruido creciente al clima real (radiación ±10/20/30 %, nubosidad ±8/15/22 puntos, temperatura ±0.5/1.0/1.5 °C). Un pronóstico meteorológico real tendría errores distintos, no necesariamente gaussianos.
- **Periodo de prueba poco representativo.** La prueba va del 19 de septiembre al 30 de noviembre de 2026, una época muy nublada, con sólo 54 horas despejadas. Además, la variable `dia_anio` no puede generalizar a días que el modelo nunca vio en el entrenamiento.
- **Un solo año y una sola planta.** No se valida con otros años ni otras ubicaciones.

**Qué cambiaría con datos reales de una planta:**

- **Ruido de medición:** sensores de irradiancia (piranómetros) y de temperatura con su propia precisión y calibración.
- **Huecos:** cortes de comunicación y datos perdidos que habría que detectar y tratar.
- **Degradación:** los paneles pierden rendimiento cada año, así que el modelo tendría que actualizarse con el tiempo.
- **Suciedad y mantenimiento:** el polvo y la limpieza cambian la producción sin cambiar el clima.
- **Sombras:** árboles, edificios o estructuras que tapan parte del campo en ciertas horas del año.
- **Recortes (curtailment):** el operador de red puede limitar la inyección, y eso no aparece en la irradiancia.
- **Pronósticos meteorológicos reales** (modelos numéricos del clima) en lugar de ruido artificial.
