# CLAUDE.md

> Reglas permanentes del proyecto **Dashboard Matriz Energética Colombia**. Léelas antes de cualquier
> modificación del código. En caso de conflicto entre este documento y una implementación existente,
> **manda este documento**, salvo que los `0X_*.md` indiquen lo contrario.

---

# Proyecto

**Nombre:** Dashboard Matriz Energética Colombia

Dashboard de la matriz energética colombiana con datos públicos de XM, con un modelo de IA local y ligero
(ajustado con fine-tuning) que añade un análisis en texto a cada gráfico.

---

# Sobre el usuario (reglas de colaboración)

- Es estudiante y quiere **entender cada paso**.
- **Antes de escribir código, explica en lenguaje simple qué vamos a hacer y por qué.**
- **Haz un cambio pequeño a la vez** y explica qué hace cada parte.

---

# Antes de escribir código

Siempre:

1. Lee toda la documentación (`01_PRD`, `02_ARCHITECTURE`, `03_ROADMAP`, `04_ESTADO`).
2. Comprende el sprint actual.
3. Identifica qué módulos se verán afectados.
4. Evalúa si existe una implementación reutilizable.
5. Explica brevemente el plan antes de empezar.

Nunca empieces a programar de inmediato.

---

# Principios de ingeniería

Priorizar: simplicidad · escalabilidad · mantenibilidad · legibilidad · reutilización.

Evitar: complejidad innecesaria · código duplicado · acoplamiento fuerte · funciones excesivamente largas.

Si existen dos soluciones, elegir la más sencilla.

---

# Arquitectura

Respetar estrictamente `02_ARCHITECTURE.md`. **La UI solo representa información; la lógica pertenece al
dominio.** El dominio es puro (sin Streamlit, sin requests, sin Ollama). Todo acceso a servicios externos
(API de XM, caché, modelo de IA) se hace mediante adaptadores que implementan puertos del dominio.
Las fronteras entre capas se verifican con `import-linter`.

---

# Datos

- Los datos de XM se descargan con un cliente propio (`infrastructure/xm_client.py`, requests + truststore)
  y se guardan en una caché local (Parquet). Nunca consultar la API desde la UI. Se usa un cliente propio
  y no `pydataxm` porque el servidor de XM no envía su certificado intermedio y la librería falla al
  conectar; `truststore` usa los certificados de Windows, sin desactivar la verificación SSL.
- No modificar ni inventar datos. Los nombres de métricas y columnas de XM están **verificados contra la
  API real** (Sprint 2).

---

# IA / proveedores externos

- Toda interacción con el modelo de IA pasa por el puerto `AnalystPort`. Nunca invocar Ollama desde la UI.
- El modelo **nunca recibe datos crudos**: solo un resumen corto calculado por el dominio.
- Si el modelo no está disponible, la app sigue funcionando (adaptador nulo).
- El modelo debe poder cambiarse (base ↔ ajustado) mediante configuración, sin tocar el código.

---

# Internacionalización

Idioma de la interfaz: español. Aun así, ningún texto visible va escrito directamente en los componentes:
se leen de `i18n/es.json`.

---

# Errores y seguridad

Nunca ignorar excepciones; mensajes útiles y registro de lo relevante. Nunca subir secretos al
repositorio: usar variables de entorno (`.env` está en `.gitignore`).

---

# Cuando exista una duda o una mejor solución

No asumas ni cambies el diseño por tu cuenta. Detente y explica: la duda/propuesta, las opciones,
ventajas/desventajas e impacto, cuál recomiendas y por qué. Espera aprobación.

---

# Desarrollo por sprints

Nunca trabajar fuera del sprint actual. Al finalizar un sprint entregar: resumen · archivos modificados ·
decisiones importantes · riesgos · próximos pasos. Reflejarlo en `04_ESTADO.md`.

---

# Definición de "terminado"

`ruff` sin errores · `mypy --strict` sin errores · `pytest` en verde · `lint-imports` en verde · sigue la
arquitectura · manejo de errores adecuado · la app arranca con `streamlit run`.
