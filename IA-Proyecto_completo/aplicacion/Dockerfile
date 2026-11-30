FROM python:3.13.17-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
ENV GRADIO_SERVER_NAME=0.0.0.0 GRADIO_SERVER_PORT=7860 GRADIO_ANALYTICS_ENABLED=False
ENV RIESGO_API_URL=http://api:8000
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install -r requirements.txt
RUN groupadd --system appgroup && useradd --system --create-home --gid appgroup appuser
ENV HOME=/home/appuser
COPY --chown=appuser:appgroup agente/ ./agente/
COPY --chown=appuser:appgroup interfaz/ ./interfaz/
USER appuser
EXPOSE 7860
CMD ["python", "-m", "interfaz.app"]
