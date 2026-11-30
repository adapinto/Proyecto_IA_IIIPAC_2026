import json
import gradio as gr

from interfaz.servicios import procesar_solicitud, ESTADO_INICIAL, ESTADO_MODELO, ESTADO_AGENTE


def crear_interfaz():

    with gr.Blocks(
        title="Sistema de Riesgo Crediticio"
    ) as interfaz:

        gr.Markdown("# Sistema inteligente de riesgo crediticio\nUniversidad Nacional Aut\u00f3noma de Honduras", elem_id="cabecera")
        with gr.Row(elem_id="distribucion"):
            with gr.Column(scale=3, min_width=340, elem_id="panel-formulario"):
                # SECCIÓN 1: INFORMACIÓN FINANCIERA

                gr.Markdown("## 1. Información financiera", elem_classes=["titulo-seccion"])

                with gr.Row(elem_classes=["fila-campos"]):

                    salario = gr.Number(
                        label="Salario mensual neto",
                        info="Ingresos después de deducciones.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                    deuda = gr.Number(
                        label="Deuda pendiente",
                        info="Monto total de deuda.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                with gr.Row(elem_classes=["fila-campos"]):

                    tasa_interes = gr.Number(
                        label="Tasa de interés (%)",
                        info="Interés de la tarjeta.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                    cambio_limite = gr.Number(
                        label="Cambio del límite crediticio (%)",
                        info="Variación del límite de crédito.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                # SECCIÓN 2: HISTORIAL CREDITICIO

                gr.Markdown("## 2. Historial crediticio", elem_classes=["titulo-seccion"])

                with gr.Row(elem_classes=["fila-campos"]):

                    mezcla_crediticia = gr.Dropdown(
                        label="Calidad de la mezcla crediticia",
                        choices=[
                            ("Sin selección", "__sin_seleccion__"),
                            ("Buena", "Good"),
                            ("Estándar", "Standard"),
                            ("Mala", "Bad")
                        ],
                        value=None,
                        interactive=True,
                        allow_custom_value=False
                    )

                    tarjetas = gr.Number(
                        label="Número de tarjetas de crédito",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                with gr.Row(elem_classes=["fila-campos"]):

                    antiguedad = gr.Number(
                        label="Antigüedad del historial (meses)",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                    consultas = gr.Number(
                        label="Número de consultas crediticias",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                # SECCIÓN 3: COMPORTAMIENTO DE PAGOS

                gr.Markdown("## 3. Comportamiento de pagos", elem_classes=["titulo-seccion"])

                with gr.Row(elem_classes=["fila-campos"]):

                    dias_atraso = gr.Number(
                        label="Días promedio de atraso",
                        info="Puede ser negativo si paga anticipadamente.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                    pagos_atrasados = gr.Number(
                        label="Número de pagos atrasados",
                        info="Cantidad de pagos fuera de plazo.",
                        value=None,
                        interactive=True,
                        elem_classes=["numero-seguro"]
                    )

                # SECCIÓN 4: BOTONES

                entradas = [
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
                ]

                with gr.Row(elem_classes=["fila-campos"]):

                    limpiar = gr.ClearButton(
                        components=entradas,
                        value="Limpiar formulario"
                    )

                    evaluar = gr.Button(
                        value="Procesar solicitud",
                        variant="primary",
                        elem_id="evaluar"
                    )

            with gr.Column(scale=2, min_width=300, elem_id="panel-resultados"):
                gr.Markdown("## 4. Resultado de la solicitud", elem_classes=["titulo-seccion"])
                gr.Markdown("**Estado de la validación**")
                mensajes = gr.HTML(value=ESTADO_INICIAL, elem_id="mensajes")
                estado_agente = gr.HTML(value=ESTADO_AGENTE, elem_id="estado-agente")
                estado_modelo = gr.HTML(value=ESTADO_MODELO, elem_id="estado-modelo")
        with gr.Accordion("Detalles técnicos · JSON", open=False, elem_id="detalles-tecnicos"):
            with gr.Tabs():
                with gr.Tab("Entrada"):
                    resultado = gr.JSON(label="Datos preparados para la API", elem_classes=["json-tecnico"])
                with gr.Tab("FastAPI"):
                    respuesta_api = gr.JSON(label="Respuesta de FastAPI", elem_classes=["json-tecnico"])
                with gr.Tab("Agente"):
                    respuesta_agente = gr.JSON(label="Respuesta del agente", elem_classes=["json-tecnico"])
        gr.Markdown("IS701 - Inteligencia Artificial \u00b7 III PAC 2026\n\nPrototipo acad\u00e9mico \u00b7 Evaluaciones simuladas con datos ficticios.", elem_id="pie")

        # SECCIÓN 6: EVENTOS

        evaluar.click(
            fn=procesar_solicitud,
            inputs=entradas,
            outputs=[resultado, mensajes, estado_modelo, respuesta_api, estado_agente, respuesta_agente]
        )

        limpiar.add([resultado, respuesta_api, respuesta_agente])
        limpiar.click(fn=lambda: (ESTADO_INICIAL, ESTADO_MODELO, ESTADO_AGENTE), inputs=[], outputs=[mensajes, estado_modelo, estado_agente], queue=False, show_progress="hidden")

        # Repetir al cargar la página el mismo reinicio que realiza ClearButton.
        interfaz.load(
            fn=None,
            inputs=[],
            outputs=entradas + [resultado, mensajes, estado_modelo, respuesta_api, estado_agente, respuesta_agente],
            js="() => " + json.dumps([None] * 11 + [ESTADO_INICIAL, ESTADO_MODELO, None, ESTADO_AGENTE, None]),
            queue=False,
            show_progress="hidden"
        ) 
    return interfaz
