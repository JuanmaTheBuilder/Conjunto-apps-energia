# Architecture Document

## Proyecto

**Nombre:** Dashboard Matriz Energética Colombia
**Versión:** 0.1

---

# 1. Objetivo

Define **cómo** está estructurado el sistema (las funcionalidades están en el PRD) para que sea
mantenible, desacoplado y fácil de explicar.

---

# 2. Objetivos de la arquitectura

- Mantenibilidad y bajo acoplamiento; separación de responsabilidades.
- Independencia de los proveedores: **fuente de datos (XM)**, **caché** y **modelo de IA** sustituibles
  sin tocar el resto.
- Poder cambiar entre el modelo base y el modelo ajustado solo con configuración.

---

# 3. Stack tecnológico

- **Plataforma:** aplicación web local · **Lenguaje:** Python 3.11+
- **UI:** Streamlit + Plotly
- **Datos:** cliente propio sobre `requests` + `truststore` (API de XM) + pandas · **Caché:** Parquet en disco (`data/cache/`)
- **IA en ejecución:** Ollama (modelo local, inicialmente `qwen2.5:1.5b`), detrás de un puerto
- **Fine-tuning (Sprints 5–7):** LoRA con Unsloth en Google Colab → GGUF → Ollama
- **Configuración:** variables de entorno (`.env`) · **i18n:** archivo `i18n/es.json`
- **Calidad:** `ruff` (lint + formato) · `mypy --strict` · `pytest` · `import-linter`

---

# 4. Arquitectura general (por capas)

```text
UI (Streamlit)
      ↓
Aplicación (casos de uso)
      ↓
Dominio (lógica pura + puertos)
      ↓
Infraestructura (adaptadores: XM, caché, Ollama)
      ↓
Proveedores externos (API de XM, disco, Ollama)
```

Cada capa solo habla con la inmediatamente inferior. La UI nunca accede a XM ni a Ollama.

---

# 5. Organización del proyecto

```text
src/matriz/
  domain/          # PURO
    entities.py    #   tipos: Fuente, SerieHoraria, ResumenGrafico...
    metrics.py     #   cálculos (porcentajes, máximos, variaciones) y build_summary()
    ports.py       #   puertos: XMDataPort, AnalystPort
  application/     # casos de uso
    get_generation_mix.py · get_demand.py · get_spot_price.py · analyze_chart.py
  infrastructure/  # adaptadores
    xm_client.py · parquet_cache.py · ollama_analyst.py · null_analyst.py
  composition.py   # ÚNICO módulo que importa infrastructure y cablea los puertos
  ui/
    app.py · pages/ (generacion, demanda, precio) · components/
  i18n/es.json
training/          # fine-tuning: build_dataset.py · finetune_colab.ipynb · Modelfile
tests/             # pruebas del dominio y de las transformaciones
data/cache/        # Parquet (ignorado por git)
```

---

# 6. Módulos principales

- **domain/metrics** — convierte series en cifras clave y en el resumen que recibe la IA.
- **application/** — un caso de uso por pantalla + `analyze_chart`.
- **infrastructure/xm_client** — habla con la API de XM (`/hourly` y `/lists`) con `requests`.
- **infrastructure/parquet_cache** — envuelve al cliente y guarda un archivo Parquet por métrica y mes.
- **infrastructure/ollama_analyst** — redacta el análisis; `null_analyst` devuelve "IA no disponible".
- **ui/pages** — una página por dashboard; las páginas no se importan entre sí.

---

# 7. Servicios y puertos

- `XMDataPort`: `get_generation(rango)`, `get_demand(rango)`, `get_spot_price(rango)` → DataFrames en
  formato largo con columnas tipadas.
- `AnalystPort`: `analyze(resumen) -> str`.

`composition.py` elige las implementaciones según `.env` (`ANALYST_MODEL`, `ANALYST_BACKEND`) y es el
único autorizado a importar `infrastructure`.

---

# 8. Flujo de datos

```text
Usuario → Página Streamlit → Caso de uso → XMDataPort → (caché Parquet | API XM) → DataFrame largo
       → metrics.build_summary() → AnalystPort → texto → Página
```

---

# 9. Persistencia

Sin base de datos. Solo caché en Parquet, una carpeta por métrica y mes. Se puede borrar sin pérdida:
se vuelve a descargar de XM.

---

# 10. Principios de desarrollo

- Funciones pequeñas y puras en el dominio; sin lógica de negocio en la UI.
- Sin dependencias circulares; adaptadores sustituibles.
- Tipado estricto en todo `src/`.
- El modelo de IA solo ve el resumen, nunca datos crudos.

# 11. Fronteras reforzadas por tooling

`import-linter` con contratos en `pyproject.toml`:

- `domain` no importa `application`, `infrastructure` ni `ui`, ni `streamlit`, `requests` ni `ollama`.
- `ui` y `application` no importan `infrastructure`.
- Solo `composition.py` importa `infrastructure`.
- Las páginas de `ui/pages` no se importan entre sí.

---

Fin del documento.
