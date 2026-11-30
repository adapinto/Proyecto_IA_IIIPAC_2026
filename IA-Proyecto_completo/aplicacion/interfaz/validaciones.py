import math


REGLAS_NUMERICAS = {
    "Monthly_Inhand_Salary": (
        "Salario mensual neto", 0, 1000000, False
    ),
    "Outstanding_Debt": (
        "Deuda pendiente", 0, 100000, False
    ),
    "Interest_Rate": (
        "Tasa de interés", 0, 100, False
    ),
    "Changed_Credit_Limit": (
        "Cambio del límite crediticio", -100, 100, False
    ),
    "Num_Credit_Card": (
        "Número de tarjetas", 0, 50, True
    ),
    "Credit_History_Age": (
        "Antigüedad del historial", 0, 900, True
    ),
    "Num_Credit_Inquiries": (
        "Consultas crediticias", 0, 100, True
    ),
    "Delay_from_due_date": (
        "Días promedio de atraso", -30, 365, True
    ),
    "Num_of_Delayed_Payment": (
        "Número de pagos atrasados", 0, 100, True
    )
}


def validar_solicitud(datos):

    errores = []

    for campo, regla in REGLAS_NUMERICAS.items():

        etiqueta, minimo, maximo, entero = regla

        valor = datos.get(campo)

        # Validar campos obligatorios

        if valor is None:
            errores.append(
                f"{etiqueta}: campo obligatorio."
            )
            continue

        # Validar tipo numérico

        if isinstance(valor, bool) or not isinstance(
            valor, (int, float)
        ):
            errores.append(
                f"{etiqueta}: debe ser un número."
            )
            continue

        # Validar números finitos

        if not math.isfinite(valor):
            errores.append(
                f"{etiqueta}: debe ser un número finito."
            )
            continue

        # Validar rango permitido

        if not minimo <= valor <= maximo:
            errores.append(
                f"{etiqueta}: debe estar entre "
                f"{minimo} y {maximo}."
            )
            continue

        # Validar números enteros

        if entero and not float(valor).is_integer():
            errores.append(
                f"{etiqueta}: debe ser un número entero."
            )

    # Validación especial del salario

    if datos.get("Monthly_Inhand_Salary") == 0:
        errores.append(
            "El salario mensual debe ser mayor que cero."
        )

    # Validación de la variable categórica

    categorias = ["Good", "Standard", "Bad"]

    if datos.get("Credit_Mix") not in categorias:
        errores.append(
            "Debe seleccionar una mezcla crediticia válida."
        )

    return errores