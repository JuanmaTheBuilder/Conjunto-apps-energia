# Contenedor para Vercel (services, runtime "container"): sirve la app de Streamlit en /apps/matriz/.
# El prefijo debe coincidir con la rewrite de vercel.json y con "app" en web/assets/proyectos.js.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

# Vercel indica el puerto en $PORT (80 por defecto).
CMD streamlit run streamlit_app.py \
    --server.port=${PORT:-80} \
    --server.address=0.0.0.0 \
    --server.baseUrlPath=apps/matriz \
    --server.headless=true
