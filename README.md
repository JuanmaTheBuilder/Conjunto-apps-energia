# Energía en Colombia · Portal de proyectos

Portal web que reúne tres proyectos de energía en una sola página, con un recorrido de lo general a lo particular:

1. **[Matriz energética de Colombia](https://github.com/JuanmaTheBuilder/Dashboard_Matriz_energetica)**: generación, demanda y precio de bolsa con datos reales de XM.
2. **[Pronóstico solar a 24–72 h](https://github.com/JuanmaTheBuilder/Pronostico_solar)**: cuánto producirá una planta de 100 kW en Medellín.
3. **[Detector de fallas y anomalías](https://github.com/JuanmaTheBuilder/Detector-de-fallas-y-anomalias)**: si esa planta produce lo que debería.

## Cómo está armado

Las tres apps son de **Streamlit** (Python). Vercel no puede ejecutar Streamlit, así que:

- Cada app se despliega gratis en **Streamlit Community Cloud** desde su propio repositorio.
- Este portal es un **sitio estático** (HTML + CSS + JS, sin build) que se publica en **Vercel** y muestra cada app embebida (`?embed=true`).
- Las tres apps y el portal usan la misma paleta (ver `.streamlit/config.toml` en cada repo y `assets/styles.css`).

```
index.html            portada con las 3 tarjetas
matriz.html           página de cada proyecto (el contenido lo dibuja assets/app.js)
pronostico.html
detector.html
assets/proyectos.js   textos, cifras y URLs de cada proyecto  <- aquí se pegan las URLs de Streamlit
assets/app.js         navegación, portada y páginas de proyecto
assets/styles.css     estilos
vercel.json           URLs limpias: /matriz, /pronostico, /detector
```

## Despliegue

### 1. Las apps en Streamlit Community Cloud

En [share.streamlit.io](https://share.streamlit.io), inicia sesión con GitHub y crea una app por repositorio (en *Advanced settings* elige Python 3.12):

| Repositorio | Rama | Archivo principal |
|---|---|---|
| Dashboard_Matriz_energetica | main | `src/matriz/ui/app.py` |
| Pronostico_solar | main | `app.py` |
| Detector-de-fallas-y-anomalias | main | `app.py` |

La Matriz no necesita secretos: sin `ANALYST_BACKEND` la IA queda apagada y el botón no aparece.

### 2. Conectar las URLs

Copia la URL de cada app (por ejemplo `https://matriz-energetica.streamlit.app`) en el campo `app` del proyecto correspondiente en `assets/proyectos.js`. Mientras esté vacío, la página muestra un aviso en lugar de la app.

### 3. El portal en Vercel

Sube este repositorio a GitHub, entra a [vercel.com/new](https://vercel.com/new), impórtalo y despliega con *Framework Preset: Other* (sin comando de build ni carpeta de salida).

## Notas

- Las apps gratuitas de Streamlit se duermen tras unos días sin visitas; la primera carga puede mostrar un botón para despertarlas y tardar unos 30 s.
- Los datos del Pronóstico (producción) y del Detector son **simulados**; los de la Matriz son reales.
