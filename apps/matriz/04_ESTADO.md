# Estado del Proyecto — Dashboard Matriz Energética Colombia

> Documento **vivo** del estado real del proyecto. Complementa a `03_ROADMAP.md` (el **plan**): aquí se
> registra lo que **de verdad** está hecho, lo pendiente y los ajustes entre sprints. Si el roadmap y la
> realidad discrepan, **manda este documento**.
>
> Última actualización: **2026-12-11**.

---

## 1. Estado por sprint

| Sprint | Tema | Estado |
|-------:|------|--------|
| 0 | Documentación base | ✅ Hecho |
| 1 | Fundación del proyecto | ✅ Hecho |
| 2 | Datos de XM | ✅ Hecho |
| 3 | Dashboard | ✅ Hecho |
| 4 | IA base (sin entrenar) | ✅ Hecho |
| 5 | Dataset de entrenamiento | ✅ Hecho (revisión manual pendiente) |
| 6 | Fine-tuning | ⏳ Pendiente |
| 7 | Integración final | ⏳ Pendiente |

Leyenda: ✅ Hecho · 🔄 En curso · ⚠️ Parcial · ⏳ Pendiente.

---

## 2. Registro de cambios / ajustes

### 2026-12-12 — Despliegue en Streamlit Community Cloud (fuera de sprint)

- **Contexto / motivo:** publicar el dashboard junto a los proyectos Pronóstico solar y Detector de
  fallas en un portal web (Vercel) que embebe cada app desplegada en Streamlit Community Cloud.
- **Qué cambió:**
  - `.streamlit/config.toml`: tema visual común con el portal y los otros dos proyectos.
  - `Container.ia_activada` (en `composition.py`): es `False` si `ANALYST_BACKEND` no es `ollama`. En
    ese caso `panel_analisis` no dibuja el botón "Analizar con IA" (en la nube no hay Ollama).
  - `ui/components/analisis.py` lee `data.get_container()` a través del módulo, para que las pruebas
    que sustituyen el contenedor lo apliquen siempre.
- **Verificación:** `ruff`, `pytest` (109 pruebas, 1 nueva: sin IA no hay botón) y `lint-imports` en
  verde. `mypy` solo reporta los 3 avisos previos de `training/finetune.py` (torch/peft/transformers no
  instalados sin el extra `train`). Conexión a XM con `certifi` (sin truststore) comprobada: el
  servidor ya envía el certificado intermedio, así que en Linux funciona sin cambios en `xm_client.py`.
- **Monorepo:** el proyecto vive ahora en `apps/matriz/` del repositorio `Conjunto-apps-energia`
  (traído con `git subtree`, conserva el historial). Para Streamlit Cloud se añadió
  `streamlit_app.py`, que pone `src/` en el `sys.path` y ejecuta `src/matriz/ui/app.py`; por eso
  `requirements.txt` lista las dependencias de `[project]` en vez de instalar el paquete, y
  `ui/app.py` usa rutas absolutas para las páginas.
- **Despliegue:** main file `apps/matriz/streamlit_app.py`, Python 3.12, sin secretos (IA apagada por
  defecto). Si se añade una dependencia en `pyproject.toml`, hay que añadirla también en
  `requirements.txt`.
- **Riesgos:** la caché Parquet en Streamlit Cloud es efímera (se vuelve a descargar al reiniciar); si
  XM vuelve a omitir el intermedio, habrá que incluirlo en un bundle de certificados.

### 2026-12-12 — Dataset de entrenamiento (Sprint 5)

- **Contexto / motivo:** preparar ejemplos "resumen → análisis" con datos reales de XM.
- **Qué cambió:**
  - `training/plantillas.py`: redacta de 3 a 5 frases por gráfico con las mismas cifras del resumen, con
    variantes de redacción elegidas con semilla fija.
  - `training/construir_dataset.py`: descarga 25 meses desde la caché, toma ventanas aleatorias de 7 a 28
    días y escribe `train.jsonl` y `eval.jsonl`. Usa el mismo prompt (`domain/prompts.py`) que la app.
  - Divisón sin solapamiento: entrenamiento de dic-2024 a oct-2026; evaluación, solo nov-2026.
- **Archivos:** `training/data/train.jsonl` (1.035 ejemplos: 345 por tipo), `training/data/eval.jsonl`
  (20 casos: 7 generación, 7 demanda, 6 precio).
- **Verificación:**
  - 0 de 1.035 análisis de entrenamiento tienen cifras sin respaldo en su resumen.
  - Formato de chat válido (sistema, usuario, asistente).
  - 24 análisis de entrenamiento repetidos (2,3 %); se dejan porque son pocos.
  - `pytest` (92 pruebas) y los demás revisores en verde.
- **Decisiones / riesgos:**
  - Los análisis de entrenamiento son **plantillas**, no redacción humana: el modelo aprenderá el estilo
    de las plantillas. Por eso la revisión manual de una muestra sigue pendiente.
  - Las cifras del análisis se redondean igual que las del resumen, así que el modelo aprende a copiar
    cifras, no a calcularlas.
- **Pendiente:** revisión manual de una muestra de ejemplos; Sprint 6 (fine-tuning en CPU).


### 2026-12-12 — IA base sin entrenar (Sprint 4)

- **Contexto / motivo:** añadir un análisis en texto a cada gráfico con un modelo local ligero.
- **Qué cambió:**
  - `domain/summary.py`: cada gráfico se resume en 6–15 líneas de cifras. Es lo único que recibe el modelo.
  - `domain/prompts.py`: prompt fijo en español y `mensajes_para()`, que usará también el entrenamiento.
  - `domain/grounding.py`: detecta cifras del análisis que no están en el resumen. Ignora fechas y horas,
    acepta redondeos y marca los números ambiguos como "7.569" para revisión.
  - `infrastructure/ollama_analyst.py` (API de chat de Ollama, temperatura 0,2, máximo 220 tokens) y
    `null_analyst.py` (IA desactivada).
  - `application/analyze_chart.py`: nunca lanza error; devuelve el texto o el motivo, y las cifras sin respaldo.
  - Botón "Analizar con IA" debajo de cada gráfico. El resultado se descarta si cambia el rango de fechas.
  - `config.py` gana `OLLAMA_URL`; el modelo por defecto pasa a `qwen2.5:0.5b`.
- **Verificación:**
  - `ruff`, `mypy --strict`, `pytest` (83 pruebas) y `lint-imports` (3 contratos) en verde.
  - Modelo `qwen2.5:0.5b` descargado en Ollama. Análisis real de 30 días de generación en **8,6 s**; todas
    sus cifras están en el resumen.
  - La app con Ollama apagado muestra el aviso "La IA no está disponible" y el resto sigue funcionando.
- **Decisiones / riesgos:**
  - `.env` local (ignorado por git) con `ANALYST_BACKEND=ollama`. Por defecto, sin `.env`, la IA está apagada.
  - La comprobación de cifras es heurística: no detecta una explicación falsa sin números ni una causa inventada.
  - El texto de los resúmenes está en español y vive en `domain/`; si se muestra en pantalla, pasará a `es.json`.
- **Pendiente:** Sprint 5 (dataset de entrenamiento).


### 2026-12-12 — Dashboard (Sprint 3)

- **Contexto / motivo:** mostrar los datos de XM en tres páginas, sin IA todavía.
- **Qué cambió:**
  - Tres páginas: generación por fuente (KPI, área diaria y dona), demanda (comercial vs. real) y precio
    de bolsa (KPI, serie horaria y perfil del día).
  - Cálculos puros en `domain/metrics.py` (participación, % renovable, hora pico, resumen del precio).
  - Filtro de fechas en la barra lateral (30 días, terminando hace 3 días por el retraso de XM).
  - `ui/data.py` cachea las consultas con `st.cache_data`; `ui/components/cargas.py` muestra el error si
    XM no responde.
  - `XMUnavailable` se movió a `domain/errors.py` para que la UI lo reconozca sin importar infraestructura.
  - Nuevo contrato de `import-linter`: las páginas no se importan entre sí.
- **Verificación:**
  - `ruff`, `mypy --strict`, `pytest` (60 pruebas) y `lint-imports` (3 contratos) en verde.
  - `streamlit run` responde en `/_stcore/health`.
  - Con datos reales de XM (30 días): generación 7.569,4 GWh, 61,3 % renovable, fuente dominante hidráulica;
    demanda y precio renderizan sin errores.
- **Decisiones / riesgos:**
  - La prueba de la app (`tests/test_app.py`) usa datos falsos y limpia la caché de Streamlit entre pruebas.
  - Pendiente de confirmar: la demanda comercial total (7.207 GWh) queda por encima de la real (7.086 GWh)
    en el periodo. No he verificado en la documentación de XM la definición exacta de cada métrica; el
    texto de la página lo describe de forma aproximada.
- **Pendiente:** Sprint 4 (IA base).


### 2026-12-12 — Datos de XM (Sprint 2)

- **Contexto / motivo:** obtener y limpiar los datos reales de generación, demanda y precio.
- **Qué cambió:**
  - Cliente propio `infrastructure/xm_client.py` (requests + truststore). Se descartó `pydataxm`: el
    servidor de XM no envía su certificado intermedio y la librería falla al conectar.
  - Caché Parquet por métrica y mes (`infrastructure/parquet_cache.py`).
  - Casos de uso `get_generation_mix`, `get_demand` y `get_spot_price`.
  - Clasificación de fuentes (`domain/sources.py`) y transformación de 24 columnas horarias a formato
    largo (`domain/transform.py`).
  - Script `scripts/descargar.py AAAA-MM`.
- **Verificación contra la API real:**
  - Métricas confirmadas en `ListadoMetricas`: `Gene/Recurso`, `DemaCome/Sistema`, `DemaReal/Sistema`,
    `PrecBolsNaci/Sistema` (máximo 31 días por consulta).
  - `ListadoRecursos` se pide con entidad `Sistema` (no `Recurso`).
  - La API devuelve **una entrada por planta** dentro de `Items`, no una lista de plantas por fecha.
  - Un día de noviembre de 2026: generación por planta = 217,2 GWh; demanda comercial ≈ 214 GWh. La
    generación por fuente suma exactamente el total por planta.
  - La prueba de red `pytest -m network` pasa.
- **Pruebas:** 40 pruebas sin red en verde; con puertos falsos y fixtures reales de XM.
- **Decisiones / riesgos:**
  - Los datos de `Type` mezclan `SOLAR` y `Solar`: la clasificación usa `EnerSource`, que es más fino.
  - `CACHE_DIR` se guarda fuera de git (`data/cache/` en `.gitignore`).
  - La caché refresca el mes reciente cada día, y un mes descargado antes de cerrar se vuelve a bajar.
- **Pendiente:** Sprint 3 (dashboard).


### 2026-12-11 — Fundación del proyecto (Sprint 1)

- **Contexto / motivo:** crear la base técnica antes de tocar datos de XM.
- **Qué cambió:** entorno virtual `.venv` (Python 3.12); `pyproject.toml` con dependencias y la
  configuración de `ruff`, `mypy --strict`, `pytest` e `import-linter`; carpetas de las 4 capas;
  `config.py` (lee `.env`), `i18n/` (textos en `es.json`), `composition.py` vacío; app Streamlit vacía;
  4 pruebas.
- **Archivos:** `pyproject.toml`, `.gitignore`, `.env.example`, `src/matriz/**`, `tests/**`.
- **Verificación:** `ruff check`, `ruff format --check`, `mypy`, `pytest` (4 pruebas) y `lint-imports`
  (2 contratos) en verde; la app responde en `/_stcore/health`; `import-linter` detecta una violación
  provocada a propósito.
- **Decisiones / riesgos:**
  - `*.md` excluidos de `ruff` porque `README.md` no está en UTF-8 (no se modificó).
  - Solo se instalaron `streamlit` y `python-dotenv`; `plotly`, `pandas` y `pydataxm` se añaden en los
    sprints que los usan.
  - Los contratos de `import-linter` de "solo `composition` importa `infrastructure`" y de
    independencia entre `ui/pages` aún no están: se añaden cuando existan esos módulos (Sprints 2–3).
- **Pendiente:** Sprint 2 (datos de XM).

### 2026-12-11 — Documentación base (Sprint 0)

### 2026-12-11 — Documentación base (Sprint 0)

- **Contexto / motivo:** el repositorio solo tenía `README.md` y `Claude.md`.
- **Qué cambió:** se crearon PRD, arquitectura, roadmap y estado; `Claude.md` se amplió con la
  gobernanza de la metodología conservando las reglas originales del usuario.
- **Archivos:** `Claude.md`, `01_PRD.md`, `02_ARCHITECTURE.md`, `03_ROADMAP.md`, `04_ESTADO.md`.
- **Decisiones:** Python + Streamlit; IA local con Ollama; fine-tuning LoRA en Google Colab (el equipo
  tiene 32 GB de RAM pero no se confirmó GPU).
- **Riesgos:** los nombres de métricas/columnas de XM están escritos de memoria y no verificados.
- **Pendiente:** aprobación del usuario; verificar métricas de XM en el Sprint 2.

---

## 3. Plantilla para futuras actualizaciones

```
### AAAA-MM-DD — <título del cambio>

- **Contexto / motivo:**
- **Qué cambió:**
- **Archivos:**
- **Decisiones / riesgos:**
- **Pendiente:**
```
