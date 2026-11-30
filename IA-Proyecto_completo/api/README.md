# API de riesgo crediticio

API desarrollada con FastAPI que expone el modelo de riesgo crediticio mediante el endpoint `POST /predict`. Recibe los datos de un solicitante, los valida con Pydantic, aplica el modelo entrenado y devuelve el nivel de riesgo (bajo, medio o alto) junto con su probabilidad.

## Estructura

```
api/
├── main.py            Aplicación FastAPI y endpoints
├── esquemas.py        Validación de los datos de entrada y salida (Pydantic)
├── prediccion.py      Carga del modelo y cálculo de la predicción
├── requirements.txt   Librerías necesarias
├── Dockerfile         Imagen de la API para Docker
└── modelo/            Archivos generados por entrenamiento/entrenamiento_corregido.ipynb
    ├── modelo_riesgo.joblib
    ├── escalador.joblib
    └── codificador.joblib
```

El script de prueba de la API está en `pruebas/probar_api.py`, en la raíz del proyecto.

## Requisitos

- Python 3.13 (versión con la que se entrenó el modelo).
- Los tres archivos de la carpeta `modelo/`. Si no existen, se generan ejecutando completo el notebook `entrenamiento/entrenamiento_corregido.ipynb`, que los guarda directamente en `api/modelo/`.

## Instalación

Desde PowerShell, en la **raíz del proyecto**:

```
py -3.13 -m venv .venv_api
.\.venv_api\Scripts\python.exe -m pip install -r .\api\requirements.txt
```

El entorno virtual `.venv_api` deja las librerías de la API separadas del resto del sistema. No se entrega con el proyecto porque pesa mucho: cada persona lo crea con estos dos comandos. Las versiones de `requirements.txt` están fijas porque un modelo guardado con joblib debe cargarse con la misma versión de scikit-learn con la que se entrenó (1.9.1).

## Ejecución

Desde la raíz del proyecto:

```
.\iniciar_api.ps1
```

Si PowerShell bloquea el script, se puede iniciar manualmente:

```
Set-Location .\api
..\.venv_api\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

- La API queda disponible en `http://127.0.0.1:8000`.
- La documentación interactiva (Swagger) está en `http://127.0.0.1:8000/docs`. Desde ahí se puede probar `/predict` con el botón **Try it out**, que ya trae un ejemplo cargado.
- Para detenerla se presiona `Ctrl + C`.
- Durante el desarrollo se puede agregar `--reload` al comando manual, para que la API se reinicie sola cada vez que cambia el código.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Mensaje de bienvenida |
| GET | `/health` | Indica si la API está activa y si el modelo se cargó correctamente |
| POST | `/predict` | Recibe los datos del solicitante y devuelve su nivel de riesgo |

### Datos de entrada de `/predict`

Todos los campos son obligatorios. Los nombres son los mismos de las columnas del dataset con el que se entrenó el modelo.

| Campo | Tipo | Valores permitidos | Descripción |
|---|---|---|---|
| `Outstanding_Debt` | número | 0 a 100,000 | Deuda pendiente en dólares |
| `Credit_Mix` | texto | `"Bad"`, `"Standard"`, `"Good"` | Calidad de la mezcla de créditos del cliente |
| `Interest_Rate` | número | 0 a 100 | Tasa de interés de la tarjeta de crédito (%) |
| `Delay_from_due_date` | entero | -30 a 365 | Días promedio de atraso en los pagos (negativo si paga antes) |
| `Changed_Credit_Limit` | número | -100 a 100 | Cambio porcentual del límite de crédito |
| `Num_Credit_Card` | entero | 0 a 50 | Número de tarjetas de crédito |
| `Credit_History_Age` | entero | 0 a 900 | Antigüedad del historial crediticio en meses |
| `Num_of_Delayed_Payment` | entero | 0 a 100 | Número de pagos atrasados |
| `Monthly_Inhand_Salary` | número | mayor que 0 y hasta 1,000,000 | Salario mensual neto en dólares |
| `Num_Credit_Inquiries` | entero | 0 a 100 | Número de consultas de crédito |

Ejemplo de solicitud:

```json
{
  "Outstanding_Debt": 2800.0,
  "Credit_Mix": "Bad",
  "Interest_Rate": 25,
  "Delay_from_due_date": 35,
  "Changed_Credit_Limit": 4.0,
  "Num_Credit_Card": 8,
  "Credit_History_Age": 90,
  "Num_of_Delayed_Payment": 18,
  "Monthly_Inhand_Salary": 2200.0,
  "Num_Credit_Inquiries": 10
}
```

### Respuesta de `/predict`

Respuesta para la solicitud de ejemplo anterior:

```json
{
  "risk_code": 2,
  "risk_level": "high",
  "score": 0.797,
  "probabilities": {
    "low": 0.0,
    "medium": 0.203,
    "high": 0.797
  }
}
```

| Campo | Significado |
|---|---|
| `risk_code` | 0 = riesgo bajo, 1 = riesgo medio, 2 = riesgo alto |
| `risk_level` | `"low"`, `"medium"` o `"high"` |
| `score` | Probabilidad del nivel predicho, entre 0 y 1. Mientras más cerca de 1, más seguro está el modelo |
| `probabilities` | Probabilidad de cada uno de los tres niveles |

### Códigos de respuesta

| Código | Cuándo ocurre |
|---|---|
| 200 | La predicción se realizó correctamente |
| 422 | Datos inválidos: falta un campo, el tipo es incorrecto, el valor está fuera de rango o la categoría no está permitida. El campo `detail` indica cuál dato falló |
| 503 | El modelo no está cargado (por ejemplo, faltan los archivos de `modelo/`) |
| 500 | Error inesperado al calcular la predicción |

Ejemplo de respuesta 422 cuando `Credit_Mix` no es una categoría válida:

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": ["body", "Credit_Mix"],
      "msg": "Input should be 'Bad', 'Standard' or 'Good'",
      "input": "Excelente",
      "ctx": {"expected": "'Bad', 'Standard' or 'Good'"}
    }
  ]
}
```

## Consumo de la API desde el agente

Ejemplo en Python con la librería `requests`, incluyendo el manejo de errores:

```python
import requests

try:
    respuesta = requests.post("http://127.0.0.1:8000/predict", json=datos_solicitante, timeout=10)
    if respuesta.status_code == 200:
        resultado = respuesta.json()
        print(resultado["risk_level"], resultado["score"])
    elif respuesta.status_code == 422:
        print("Datos inválidos:", respuesta.json()["detail"])
    else:
        print("Error de la API:", respuesta.status_code, respuesta.json()["detail"])
except requests.exceptions.ConnectionError:
    print("La API no está ejecutándose")
except requests.exceptions.Timeout:
    print("La API tardó demasiado en responder")
```

Relación entre la respuesta de la API y las reglas mínimas del agente que pide el enunciado:

| `risk_level` | Decisión del agente |
|---|---|
| `"high"` | Rechazar solicitud y recomendar educación financiera |
| `"medium"` | Solicitar documentación adicional y evaluar nuevamente |
| `"low"` | Aprobar solicitud con condiciones estándar |

## Prueba rápida

Con la API ejecutándose, en otra terminal desde la raíz del proyecto:

```
.\iniciar_pruebas.ps1
```

o, sin el script: `.\.venv_api\Scripts\python.exe .\pruebas\probar_api.py`

El script consulta `/health`, envía tres solicitantes de ejemplo (uno de cada nivel de riesgo) y una solicitud con datos inválidos, y muestra las respuestas.

## Sobre el modelo

- Árbol de decisión con profundidad máxima 5, entrenado en `entrenamiento/entrenamiento_corregido.ipynb`.
- Con clientes que el modelo no vio durante el entrenamiento obtiene una exactitud de 0.71 y un F1 de 0.69.
- Antes de predecir, la API aplica los mismos pasos del entrenamiento: codifica `Credit_Mix` (Bad = 0, Standard = 1, Good = 2), ordena las columnas como en el entrenamiento y las escala con el StandardScaler guardado.
- Al iniciar, la API comprueba que las variables del modelo coincidan con los campos de entrada. Si el modelo se vuelve a entrenar con otras variables, `/health` lo indica y `/predict` responde con código 503.
