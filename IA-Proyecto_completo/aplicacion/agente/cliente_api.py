import math

import requests

from .config import API_TIMEOUT, API_URL

CLASES = ("low", "medium", "high")

MENSAJES_HTTP = {
    422: "La API rechazó los datos.",
    500: "Error interno de predicción.",
    503: "El modelo no está disponible.",
}


class ErrorAPI(Exception):
    """Error al consultar la API de predicción."""


def consultar_modelo(datos):
    """Envía los datos del solicitante a POST /predict y devuelve la predicción ya revisada."""
    try:
        respuesta = requests.post(API_URL, json=datos, timeout=API_TIMEOUT)
    except requests.exceptions.Timeout as error:
        raise ErrorAPI("La API tardó demasiado en responder.") from error
    except requests.exceptions.RequestException as error:
        raise ErrorAPI("No se pudo conectar con FastAPI. Compruebe el servidor.") from error

    if respuesta.status_code != 200:
        mensaje = MENSAJES_HTTP.get(respuesta.status_code, "Respuesta inesperada.")
        raise ErrorAPI(f"HTTP {respuesta.status_code}: {mensaje}")

    try:
        prediccion = respuesta.json()
    except ValueError as error:
        raise ErrorAPI("La API devolvió una respuesta incompatible.") from error

    if not respuesta_valida(prediccion):
        raise ErrorAPI("La API devolvió una respuesta incompatible.")

    return prediccion


def es_probabilidad(valor):
    """Indica si el valor es un número entre 0 y 1."""
    return type(valor) in (int, float) and math.isfinite(valor) and 0 <= valor <= 1


def respuesta_valida(prediccion):
    """Comprueba que la respuesta tenga el formato acordado con la API."""
    if not isinstance(prediccion, dict):
        return False

    codigo = prediccion.get("risk_code")
    nivel = prediccion.get("risk_level")
    score = prediccion.get("score")
    probabilidades = prediccion.get("probabilities")

    # El código debe ser 0, 1 o 2 y corresponder al nivel en texto
    if type(codigo) is not int or codigo not in range(3) or CLASES[codigo] != nivel:
        return False

    # Deben venir las tres probabilidades, cada una entre 0 y 1
    if not isinstance(probabilidades, dict) or set(probabilidades) != set(CLASES):
        return False
    if not es_probabilidad(score) or not all(es_probabilidad(p) for p in probabilidades.values()):
        return False

    # Las probabilidades suman 1 y el score es la probabilidad del nivel predicho
    if abs(sum(probabilidades.values()) - 1) > 0.001:
        return False
    return abs(score - probabilidades[nivel]) <= 0.001
