# Decisiones mínimas que pide el enunciado para cada nivel de riesgo.
REGLAS = {
    "low": ("BAJO", "Aprobar solicitud con condiciones estándar."),
    "medium": ("MEDIO", "Solicitar documentación adicional y evaluar nuevamente."),
    "high": ("ALTO", "Rechazar solicitud y recomendar educación financiera."),
}

# Por debajo de esta probabilidad el modelo no está seguro y se pide revisión manual.
UMBRAL_CONFIANZA = 0.60

# Umbrales para describir los datos del solicitante. Salen de las primeras
# divisiones del árbol de decisión (deuda 1,494; tasa 20.5; atraso 15.5 días)
# y de la distribución de los datos de entrenamiento.
DEUDA_ALTA = 1500
TASA_ALTA = 20
TASA_BAJA = 10
PAGOS_ATRASADOS_ALTO = 15
PAGOS_ATRASADOS_BAJO = 5
DIAS_ATRASO_ALTO = 15
DIAS_ATRASO_BAJO = 5


def describir_factores(datos):
    """Separa los datos del solicitante en los que aumentan y los que reducen el riesgo."""
    aumentan = []
    reducen = []

    deuda = datos.get("Outstanding_Debt")
    if deuda is not None:
        if deuda > DEUDA_ALTA:
            aumentan.append(f"deuda pendiente alta ({deuda:,.2f})")
        else:
            reducen.append(f"deuda pendiente moderada ({deuda:,.2f})")

    mezcla = datos.get("Credit_Mix")
    if mezcla == "Bad":
        aumentan.append("mezcla crediticia mala")
    elif mezcla == "Good":
        reducen.append("mezcla crediticia buena")

    tasa = datos.get("Interest_Rate")
    if tasa is not None:
        if tasa > TASA_ALTA:
            aumentan.append(f"tasa de interés alta ({tasa:g} %)")
        elif tasa <= TASA_BAJA:
            reducen.append(f"tasa de interés baja ({tasa:g} %)")

    pagos = datos.get("Num_of_Delayed_Payment")
    if pagos is not None:
        if pagos >= PAGOS_ATRASADOS_ALTO:
            aumentan.append(f"{pagos} pagos atrasados")
        elif pagos <= PAGOS_ATRASADOS_BAJO:
            reducen.append(f"solo {pagos} pagos atrasados")

    dias = datos.get("Delay_from_due_date")
    if dias is not None:
        if dias > DIAS_ATRASO_ALTO:
            aumentan.append(f"{dias} días promedio de atraso")
        elif dias <= DIAS_ATRASO_BAJO:
            reducen.append(f"{dias} días promedio de atraso")

    return aumentan, reducen


def tomar_decision(risk_level, score, datos=None):
    """Aplica las reglas al nivel de riesgo que devolvió la API y justifica la decisión."""
    if risk_level not in REGLAS:
        return {"exito": False, "error": "Categoría de riesgo desconocida."}

    categoria, decision = REGLAS[risk_level]
    aumentan, reducen = describir_factores(datos or {})
    revision_manual = score < UMBRAL_CONFIANZA

    partes = [f"El modelo clasificó la solicitud con riesgo {categoria}, con una probabilidad de {score:.2%}."]
    if aumentan:
        partes.append("Datos que aumentan el riesgo: " + ", ".join(aumentan) + ".")
    if reducen:
        partes.append("Datos que reducen el riesgo: " + ", ".join(reducen) + ".")
    if revision_manual:
        partes.append("La probabilidad es menor a 60 %, por lo que se recomienda además una revisión manual.")

    return {
        "exito": True,
        "nivel_riesgo": categoria,
        "score": score,
        "decision": decision,
        "justificacion": " ".join(partes),
        "revision_manual": revision_manual,
    }
