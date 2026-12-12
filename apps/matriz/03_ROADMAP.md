# Development Roadmap

## Proyecto

**Dashboard Matriz Energética Colombia** — Versión 0.1

---

# Filosofía del roadmap

Desarrollo incremental. Cada sprint produce una aplicación **funcional y estable**. No se desarrollan
funcionalidades parcialmente terminadas. Cada sprint debe: pasar lint/tipado/tests · ser demostrable.

---

# Sprint 0 — Documentación base

## Objetivo
Dejar por escrito qué se construye y cómo, antes de programar.

## Entregables
- `Claude.md`, `01_PRD.md`, `02_ARCHITECTURE.md`, `03_ROADMAP.md`, `04_ESTADO.md`.

## Resultado esperado
Documentos revisados y aprobados por el usuario.

---

# Sprint 1 — Fundación del proyecto

## Objetivo
Crear la base técnica.

## Entregables
- `pyproject.toml`, entorno virtual, estructura de carpetas (ver `02_ARCHITECTURE.md`), `.gitignore`.
- `ruff`, `mypy --strict`, `pytest`, `import-linter` configurados.
- `i18n/es.json` y lectura de `.env`.
- App Streamlit vacía.

## Resultado esperado
`streamlit run` abre una página vacía y todas las revisiones de calidad pasan.

---

# Sprint 2 — Datos de XM

## Objetivo
Obtener y limpiar los datos reales.

## Entregables
- `XMDataPort` + `xm_client` (cliente propio con `requests`; no se usa `pydataxm` porque falla con el certificado de XM) + `parquet_cache`.
- Paso de 24 columnas horarias a formato largo.
- Cruce `Gene/Recurso` con `ListadoRecursos` para obtener la fuente.
- Verificación de nombres de métricas/columnas contra la API real; actualizar PRD si difieren.
- Pruebas de las transformaciones.

## Resultado esperado
Un script descarga un mes y muestra tablas limpias de generación, demanda y precio.

---

# Sprint 3 — Dashboard

## Objetivo
Mostrar los datos.

## Entregables
- Páginas Generación, Demanda y Precio de bolsa con filtro de fechas, gráficos Plotly y KPIs.
- `domain/metrics.py` con los cálculos (probados).

## Resultado esperado
Dashboard completo y útil, sin IA.

---

# Sprint 4 — IA base (sin entrenar)

## Objetivo
Añadir análisis en texto con un modelo local.

## Entregables
- `AnalystPort`, `build_summary()`, `OllamaAnalyst` (modelo base), `NullAnalyst`.
- Botón "Analizar" en cada gráfico.

## Resultado esperado
Cada gráfico tiene análisis de IA local; sin Ollama la app sigue funcionando.

---

# Sprint 5 — Dataset de entrenamiento

## Objetivo
Preparar los ejemplos para ajustar el modelo.

## Entregables
- `training/build_dataset.py`: ~1.000 pares resumen→análisis (JSONL) a partir de datos históricos.
- Revisión manual de una muestra; conjunto de 20 casos de prueba separado.

## Resultado esperado
`dataset.jsonl` de calidad revisada.

---

# Sprint 6 — Fine-tuning

## Objetivo
Especializar el modelo.

## Entregables
- LoRA sobre Qwen2.5-0.5B-Instruct en CPU (transformers + peft), sin GPU. Sin Colab.
- Exportación a GGUF, `Modelfile` y `ollama create matriz-analista`.
- Comparación modelo base vs. ajustado en los 20 casos de prueba.

## Resultado esperado
Modelo ajustado en Ollama y evidencia de si mejora.

---

# Sprint 7 — Integración final

## Objetivo
Usar el modelo ajustado en el dashboard.

## Entregables
- Selección del modelo vía `.env` (`ANALYST_MODEL`).
- Documentación final y `04_ESTADO.md` al día.

## Resultado esperado
Dashboard funcionando con el modelo ajustado.

---

# Criterios de finalización (por sprint)

- `ruff`, `mypy --strict`, `pytest` y `lint-imports` en verde.
- Sin errores críticos conocidos · funcionalidad demostrable.
- Compatible con el resto del sistema.

---

# Estrategia de desarrollo

- No construir pantallas sin funcionalidad.
- No añadir características fuera del PRD.
- Mantener el sistema funcional al terminar cada sprint.
- El proyecto ya cumple el objetivo al cierre del Sprint 4; los Sprints 5–7 lo especializan.

---

Fin del roadmap.
