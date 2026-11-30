from html import escape

from agente import evaluar_solicitud
from interfaz.validaciones import (
    validar_solicitud,
    REGLAS_NUMERICAS
)


def preparar_solicitud(
    salario,
    deuda,
    tasa_interes,
    cambio_limite,
    mezcla_crediticia,
    tarjetas,
    antiguedad,
    consultas,
    dias_atraso,
    pagos_atrasados
):

    datos = {
        "Monthly_Inhand_Salary": salario,
        "Outstanding_Debt": deuda,
        "Interest_Rate": tasa_interes,
        "Changed_Credit_Limit": cambio_limite,
        "Credit_Mix": mezcla_crediticia,
        "Num_Credit_Card": tarjetas,
        "Credit_History_Age": antiguedad,
        "Num_Credit_Inquiries": consultas,
        "Delay_from_due_date": dias_atraso,
        "Num_of_Delayed_Payment": pagos_atrasados
    }

    errores = validar_solicitud(datos)

    if errores:
        return None, "\n".join(errores)

    # Normalizar los tipos numéricos

    for campo, regla in REGLAS_NUMERICAS.items():

        requiere_entero = regla[3]

        if requiere_entero:
            datos[campo] = int(datos[campo])
        else:
            datos[campo] = float(datos[campo])

    return datos, "Datos validados correctamente."

ESTADO_INICIAL = '<div class="validacion espera"><strong>Esperando datos</strong><p>Complete el formulario y presione Procesar solicitud.</p></div>'

def presentar_validacion(*entradas):
    datos, mensaje = preparar_solicitud(*entradas)
    if datos is None:
        errores = mensaje.splitlines()
        items = "".join(f"<li>{escape(error)}</li>" for error in errores)
        return None, f'<div class="validacion error" role="status"><strong>Revise los datos</strong><p>Errores encontrados: {len(errores)}</p><ul>{items}</ul></div>'
    return datos, '<div class="validacion exito" role="status"><strong>Datos validados correctamente</strong><p>Datos preparados para la evaluación.</p></div>'


ESTADO_MODELO = '<section class="modelo-panel modelo-espera" role="status"><h3>Evaluación del modelo</h3><p>Esperando una solicitud válida.</p></section>'

ESTADO_AGENTE = '<section class="agente-panel modelo-espera"><h3>Interpretación del agente</h3><p>Esperando una evaluación válida.</p></section>'

def procesar_solicitud(*entradas):
    datos, mensaje = presentar_validacion(*entradas)
    if datos is None:
        return None, mensaje, ESTADO_MODELO, None, ESTADO_AGENTE, None
    evaluacion = evaluar_solicitud(datos)
    if not evaluacion["exito"]:
        error = escape(evaluacion["error"])
        return datos, mensaje, f'<section class="modelo-panel modelo-aviso" role="status"><h3>Evaluación no disponible</h3><p>{error}</p></section>', None, '<section class="agente-panel modelo-aviso"><h3>Interpretación no disponible</h3><p>No se emitió una decisión simulada.</p></section>', evaluacion
    r = evaluacion["prediccion_modelo"]
    etiquetas = {"low": "Bajo", "medium": "Medio", "high": "Alto"}
    nivel = r['risk_level']
    barras = []
    for k, etiqueta in etiquetas.items():
        valor = r['probabilities'][k]
        ancho = max(0, min(100, valor * 100))
        barras.append(f'<div class="prob-fila"><div class="prob-etiqueta"><span>Riesgo {etiqueta.lower()}</span><strong>{valor:.2%}</strong></div><div class="prob-pista"><div class="prob-barra {k}" style="width:{ancho:.4f}%"></div></div></div>')
    panel = f'''<section class="modelo-panel" role="status"><h3>Evaluación del modelo</h3>
    <div class="modelo-resumen"><div><span>Nivel de riesgo predicho</span><strong class="nivel {nivel}">{etiquetas[nivel]}</strong></div><div><span>Probabilidad estimada</span><strong>{r['score']:.2%}</strong></div></div>
    <h4>Distribución de probabilidades</h4>{''.join(barras)}
</section>'''
    agente = f'''<section class="agente-panel agente-{nivel}" role="status"><h3>Interpretación del agente</h3>
    <strong class="decision-agente">{escape(evaluacion["decision"])}</strong><p>{escape(evaluacion["justificacion"])}</p>
</section>'''
    return datos, mensaje, panel, r, agente, evaluacion
