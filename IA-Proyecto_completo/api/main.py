from fastapi import FastAPI, HTTPException

from esquemas import RespuestaPrediccion, SolicitudCredito
from prediccion import cargar_archivos, predecir_riesgo

app = FastAPI(
    title="API de riesgo crediticio",
    description="Recibe los datos de un solicitante de crédito y devuelve su nivel de riesgo: bajo, medio o alto.",
    version="1.0.0",
)

modelo = None
escalador = None
codificador = None
error_carga = None

try:
    modelo, escalador, codificador = cargar_archivos()

    variables_modelo = set(escalador.feature_names_in_)
    variables_api = set(SolicitudCredito.model_fields)
    if variables_modelo != variables_api:
        error_carga = (f"Las variables del modelo {sorted(variables_modelo)} "
                       f"no coinciden con las de la API {sorted(variables_api)}")
except Exception as error:
    error_carga = f"No se pudo cargar el modelo: {error}"


@app.get("/")
def inicio():
    return {"message": "API de riesgo crediticio. La documentación está en /docs"}


@app.get("/health")
def health():
    return {
        "status": "ok" if error_carga is None else "error",
        "model_loaded": error_carga is None,
        "detail": error_carga,
    }


@app.post("/predict", response_model=RespuestaPrediccion)
def predict(solicitud: SolicitudCredito):
    if error_carga is not None:
        raise HTTPException(status_code=503, detail=error_carga)

    try:
        return predecir_riesgo(solicitud.model_dump(), modelo, escalador, codificador)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Error al calcular la predicción: {error}")
