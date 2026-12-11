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
| 2 | Datos de XM | ⏳ Pendiente |
| 3 | Dashboard | ⏳ Pendiente |
| 4 | IA base (sin entrenar) | ⏳ Pendiente |
| 5 | Dataset de entrenamiento | ⏳ Pendiente |
| 6 | Fine-tuning | ⏳ Pendiente |
| 7 | Integración final | ⏳ Pendiente |

Leyenda: ✅ Hecho · 🔄 En curso · ⚠️ Parcial · ⏳ Pendiente.

---

## 2. Registro de cambios / ajustes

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
