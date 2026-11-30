import os

API_URL = os.getenv("RIESGO_API_URL", "http://127.0.0.1:8000").rstrip("/")
if not API_URL.endswith("/predict"):
    API_URL += "/predict"
API_TIMEOUT = 10
