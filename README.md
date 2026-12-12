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
index.html, matriz.html,      portal estático (se publica en Vercel)
pronostico.html, detector.html
assets/proyectos.js           textos, cifras y URLs de cada app  <- aquí se pegan las URLs de Streamlit
assets/app.js, styles.css     navegación, páginas y estilos
vercel.json, .vercelignore    URLs limpias (/matriz…) y exclusión de apps/ del sitio
.streamlit/config.toml        tema común de las 3 apps (Streamlit Cloud lo lee de la raíz)
apps/matriz/                  app Streamlit (paquete Python por capas, ver su CLAUDE.md y 0X_*.md)
apps/pronostico/              app Streamlit + scripts del modelo
apps/detector/                app Streamlit + scripts de simulación y detección
```

## Por qué Vercel + Streamlit Cloud

Las tres apps son de **Streamlit** y Vercel no puede ejecutar Streamlit (necesita un servidor siempre encendido). Por eso:

- Las apps se despliegan gratis en **Streamlit Community Cloud**, las tres desde este mismo repositorio.
- El portal es un sitio estático en **Vercel** que muestra cada app embebida (`?embed=true`).

## Despliegue

### 1. Las apps en Streamlit Community Cloud

En [share.streamlit.io](https://share.streamlit.io), inicia sesión con GitHub y crea **tres apps** desde este repositorio (rama `main`, y en *Advanced settings* Python 3.12):

| App | Archivo principal |
|---|---|
| Matriz energética | `apps/matriz/streamlit_app.py` |
| Pronóstico solar | `apps/pronostico/app.py` |
| Detector de fallas | `apps/detector/app.py` |

Streamlit Cloud usa el `requirements.txt` que está junto a cada archivo principal. La Matriz no necesita secretos: sin `ANALYST_BACKEND` la IA queda apagada y su botón no aparece.

### 2. Conectar las URLs

Copia la URL de cada app (por ejemplo `https://matriz-energetica.streamlit.app`) en el campo `app` de su proyecto en `assets/proyectos.js` y haz commit. Mientras esté vacío, la página muestra un aviso en lugar de la app.

### 3. El portal en Vercel

En [vercel.com/new](https://vercel.com/new) importa este repositorio con *Framework Preset: Other*, sin comando de build ni carpeta de salida (directorio raíz: `./`). Cada push a `main` lo vuelve a publicar.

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
