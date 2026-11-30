from typing import Literal

from pydantic import BaseModel, Field


class SolicitudCredito(BaseModel):
    """Datos del solicitante que recibe el endpoint /predict."""

    Outstanding_Debt: float = Field(ge=0, le=100000, description="Deuda pendiente en dólares")
    Credit_Mix: Literal["Bad", "Standard", "Good"] = Field(description="Calidad de la mezcla de créditos del cliente")
    Interest_Rate: float = Field(ge=0, le=100, description="Tasa de interés de la tarjeta de crédito (%)")
    Delay_from_due_date: int = Field(ge=-30, le=365, description="Días promedio de atraso en los pagos (negativo si paga antes)")
    Changed_Credit_Limit: float = Field(ge=-100, le=100, description="Cambio porcentual del límite de crédito")
    Num_Credit_Card: int = Field(ge=0, le=50, description="Número de tarjetas de crédito")
    Credit_History_Age: int = Field(ge=0, le=900, description="Antigüedad del historial crediticio en meses")
    Num_of_Delayed_Payment: int = Field(ge=0, le=100, description="Número de pagos atrasados")
    Monthly_Inhand_Salary: float = Field(gt=0, le=1000000, description="Salario mensual neto en dólares")
    Num_Credit_Inquiries: int = Field(ge=0, le=100, description="Número de consultas de crédito")

    model_config = {
        "json_schema_extra": {
            "examples": [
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
            ]
        }
    }


class RespuestaPrediccion(BaseModel):
    """Resultado que devuelve el endpoint /predict."""

    risk_code: int = Field(description="Nivel de riesgo: 0 = bajo, 1 = medio, 2 = alto")
    risk_level: Literal["low", "medium", "high"] = Field(description="Nivel de riesgo en texto")
    score: float = Field(description="Probabilidad (0 a 1) del nivel de riesgo predicho")
    probabilities: dict[str, float] = Field(description="Probabilidad de cada nivel de riesgo")
