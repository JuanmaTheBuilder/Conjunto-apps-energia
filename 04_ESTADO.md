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
| 3 | Dashboard | ⏳ Pendiente |
| 4 | IA base (sin entrenar) | ⏳ Pendiente |
| 5 | Dataset de entrenamiento | ⏳ Pendiente |
| 6 | Fine-tuning | ⏳ Pendiente |
| 7 | Integración final | ⏳ Pendiente |

Leyenda: ✅ Hecho · 🔄 En curso · ⚠️ Parcial · ⏳ Pendiente.

---

## 2. Registro de cambios / ajustes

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
