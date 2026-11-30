from pathlib import Path

import joblib
import pandas as pd

CARPETA_MODELO = Path(__file__).parent / "modelo"

NIVELES_RIESGO = {0: "low", 1: "medium", 2: "high"}


def cargar_archivos():
    """Carga el modelo, el escalador y el codificador guardados por el notebook de entrenamiento."""
    modelo = joblib.load(CARPETA_MODELO / "modelo_riesgo.joblib")
    escalador = joblib.load(CARPETA_MODELO / "escalador.joblib")
    codificador = joblib.load(CARPETA_MODELO / "codificador.joblib")
    return modelo, escalador, codificador


def predecir_riesgo(datos, modelo, escalador, codificador):
    """Aplica los mismos pasos del entrenamiento a un solicitante y devuelve su nivel de riesgo."""
    solicitante = pd.DataFrame([datos])

    solicitante[["Credit_Mix"]] = codificador.transform(solicitante[["Credit_Mix"]])
    solicitante = solicitante[escalador.feature_names_in_]

    x = escalador.transform(solicitante)
    nivel = int(modelo.predict(x)[0])
    probabilidades = dict(zip(modelo.classes_, modelo.predict_proba(x)[0]))

    return {
        "risk_code": nivel,
        "risk_level": NIVELES_RIESGO[nivel],
        "score": round(float(probabilidades[nivel]), 4),
        "probabilities": {
            NIVELES_RIESGO[int(clase)]: round(float(probabilidad), 4)
            for clase, probabilidad in probabilidades.items()
        },
    }
