# Conjunto de apps de energía

Un solo repositorio con tres proyectos de energía y un portal web que los presenta juntos, de lo general a lo particular:

| # | Proyecto | Carpeta | Datos |
|---|---|---|---|
| 1 | **Matriz energética de Colombia**: generación por fuente, demanda y precio de bolsa | [`apps/matriz`](apps/matriz) | Reales (API de XM, en vivo) |
| 2 | **Pronóstico solar a 24–72 h** de una planta de 100 kW en Medellín | [`apps/pronostico`](apps/pronostico) | Clima real, producción simulada |
| 3 | **Detector de fallas y anomalías** en esa planta | [`apps/detector`](apps/detector) | Simulados |

Cada carpeta de `apps/` conserva el historial de su repositorio original y su propio README.

## Estructura

```
vercel.json                   services: portal estático + 3 apps en contenedores, y sus rutas
web/                          portal estático (service "portal", en /)
  index.html, matriz/, pronostico/, detector/
  assets/proyectos.js         textos, cifras y rutas de cada app
  assets/app.js, styles.css   navegación, páginas y estilos
apps/matriz/                  app Streamlit (Dockerfile, paquete Python por capas)
apps/pronostico/              app Streamlit + scripts del modelo (Dockerfile)
apps/detector/                app Streamlit + scripts de simulación (Dockerfile)
.streamlit/config.toml        tema común (Streamlit Cloud lo lee de la raíz)
```

## Cómo se despliega en Vercel

Vercel publica el repositorio como **un solo proyecto con varios services** (`vercel.json`):

| Service | Ruta pública | Qué es |
|---|---|---|
| `portal` | `/` | Sitio estático de `web/` |
| `matriz` | `/apps/matriz/` | Contenedor con `apps/matriz/Dockerfile` |
| `pronostico` | `/apps/pronostico/` | Contenedor con `apps/pronostico/Dockerfile` |
| `detector` | `/apps/detector/` | Contenedor con `apps/detector/Dockerfile` |

Vercel no puede ejecutar Streamlit como función normal, así que cada app va en un contenedor. Cada Dockerfile arranca Streamlit con `--server.baseUrlPath=apps/<app>`, que debe coincidir con la ruta de la tabla. El portal muestra cada app en un `iframe` del mismo dominio, así que no hay bindings entre services: las apps no se llaman entre sí.

Cambiar la ruta de una app implica tres cambios que deben coincidir: `vercel.json`, `--server.baseUrlPath` del Dockerfile y el campo `app` de `web/assets/proyectos.js`.

Alternativa sin contenedores: desplegar cada app en Streamlit Community Cloud y apuntar el campo `app` a su URL. Vercel entonces solo sirve el portal.

## Correr en local

```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r apps/matriz/requirements.txt -r apps/pronostico/requirements.txt -r apps/detector/requirements.txt

streamlit run apps/matriz/streamlit_app.py --server.port 8501
streamlit run apps/pronostico/app.py --server.port 8502
streamlit run apps/detector/app.py --server.port 8503
python -m http.server 5500   # el portal (las URLs limpias /matriz… solo funcionan en Vercel; en local usa /matriz.html)
```

Para las pruebas y revisores de la Matriz: `cd apps/matriz && pip install -e ".[dev]"` y luego `pytest`, `ruff check .`, `mypy`, `lint-imports`.

## Notas

- Las apps gratuitas de Streamlit se duermen tras unos días sin visitas; la primera carga puede tardar unos 30 s.
- Los datos del Pronóstico (producción) y del Detector son **simulados**; los de la Matriz son reales.
