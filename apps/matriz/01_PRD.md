# Product Requirements Document (PRD)

## Proyecto

**Nombre:** Dashboard Matriz Energética Colombia
**Versión:** 0.1
**Estado:** Draft

---

# 1. Visión del producto

## Problema

La información del sistema eléctrico colombiano es pública (XM), pero está publicada como tablas con 24
columnas horarias que cuesta leer y comparar. Una persona que quiere entender "cómo está la matriz
energética" debe descargar, limpiar y graficar los datos, y además interpretarlos.

## Solución

Un dashboard web local que descarga los datos públicos de XM, los muestra en gráficos claros
(generación por fuente, demanda y precio de bolsa) y, bajo cada gráfico, ofrece un análisis en texto
escrito por un modelo de IA que corre en el propio computador del usuario.

El usuario elige el rango de fechas; el sistema se encarga de descargar, limpiar, graficar y analizar.

---

# 2. Objetivo principal

Que un usuario pueda ver la matriz energética de un periodo cualquiera y leer, en menos de 30 segundos y
sin conexión a servicios de IA externos, un análisis correcto de cada gráfico.

---

# 3. Principios del producto

- **Local y privado:** el modelo de IA corre en el computador; no se envían datos a terceros.
- **Ligero:** el modelo es pequeño (0.5–1.5B parámetros) y funciona sin GPU.
- **Fiel a los datos:** el análisis solo cita cifras que están en el resumen calculado; nunca inventa.
- **Útil sin IA:** si el modelo no está disponible, el dashboard sigue funcionando.

---

# 4. Usuario objetivo

Un estudiante (el propio autor) que quiere entender el sector eléctrico colombiano y aprender
ingeniería de datos e IA aplicada. Perfil único por ahora.

---

# 5. Flujo principal

1. El usuario abre el dashboard y elige un rango de fechas.
2. El sistema obtiene los datos (de la caché local o de XM) y los transforma.
3. Se muestran los gráficos y los indicadores clave.
4. El usuario pulsa "Analizar" en un gráfico.
5. El sistema calcula un resumen de las cifras y el modelo local redacta el análisis.

---

# 6. Funcionalidades principales

## Generación por fuente
Aporte de cada tecnología (hidráulica, térmica, solar, eólica, otras) a lo largo del tiempo y en
porcentaje. Datos: métrica `Gene` por `Recurso`, cruzada con el catálogo `ListadoRecursos`.

## Demanda
Evolución de la demanda comercial y real de energía. Datos: `DemaCome`, `DemaReal`.

## Precio de bolsa
Evolución del precio horario/diario de la energía en bolsa. Datos: `PrecBolsNaci`.

## Análisis con IA
Texto breve (3–5 frases) por gráfico, generado por un modelo local a partir de un resumen calculado.
Fase posterior: modelo ajustado con fine-tuning (LoRA) a este tipo de análisis.

> Los nombres exactos de métricas y columnas se **confirman contra la API real** en el Sprint 2.

---

# 7. Interfaces (pantallas)

- **Generación** — gráfico por fuente, % de la matriz, KPIs, botón Analizar.
- **Demanda** — serie de demanda comercial vs. real, KPIs, botón Analizar.
- **Precio de bolsa** — serie de precio, máximos/mínimos, KPIs, botón Analizar.

Selector de fechas común a las tres pantallas.

---

# 8. Restricciones funcionales

El sistema nunca debe:

- Enviar datos o resúmenes a servicios de IA externos.
- Mostrar un análisis con cifras que no estén en los datos.
- Dejar de funcionar si Ollama o el modelo no están instalados.
- Consultar la API de XM directamente desde la interfaz.

---

# 9. Métricas de éxito

El producto será exitoso cuando:

- Los tres dashboards cargan un mes de datos en menos de 10 s (con caché).
- El análisis tarda menos de 30 s en un laptop sin GPU.
- En 20 casos de prueba, el modelo ajustado cita correctamente las cifras y mejora al modelo base.

---

# 10. Visión futura

- Más variables (emisiones, embalses, intercambios internacionales).
- Comparación entre periodos y alertas de cambios fuertes.
- Pronóstico de demanda o precio.

---

Fin del PRD.
