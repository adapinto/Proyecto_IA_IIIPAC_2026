from .cliente_api import ErrorAPI, consultar_modelo
from .reglas import tomar_decision


def evaluar_solicitud(datos_solicitante: dict) -> dict:
    """Consulta la API con los datos del solicitante y aplica las reglas de decisión."""
    try:
        prediccion = consultar_modelo(datos_solicitante)
    except ErrorAPI as error:
        return {
            "exito": False,
            "error": str(error),
            "decision": "No se pudo evaluar la solicitud.",
            "justificacion": str(error),
            "prediccion_modelo": None,
        }

    resultado = tomar_decision(prediccion["risk_level"], prediccion["score"], datos_solicitante)
    resultado["prediccion_modelo"] = prediccion
    return resultado
