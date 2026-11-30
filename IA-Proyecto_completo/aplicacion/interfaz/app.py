import os

from pathlib import Path

import gradio as gr

from interfaz.componentes import crear_interfaz


# Seleccionar el tema claro y proteger los campos numéricos.
JS_PROTEGER_NUMEROS = """
() => {
    const url = new URL(window.location.href);

    if (url.searchParams.get('__theme') !== 'light') {
        url.searchParams.set('__theme', 'light');
        window.location.replace(url.toString());
        return;
    }

    if (window.__riesgoWheelProtegido) return;

    window.__riesgoWheelProtegido = true;

    window.addEventListener('wheel', (evento) => {

        const ruta = evento.composedPath();
        const campo = ruta.find(elemento =>
            elemento instanceof HTMLInputElement &&
            elemento.type === 'number' &&
            elemento.closest('.numero-seguro')
        );
        let activo = document.activeElement;
        while (activo?.shadowRoot?.activeElement) {
            activo = activo.shadowRoot.activeElement;
        }
        // Quitar el foco antes de la acción nativa de la rueda,
        // incluso cuando el puntero está fuera del campo.
        if (activo instanceof HTMLInputElement &&
            activo.type === 'number' && activo.closest('.numero-seguro')) {
            activo.blur();
        }
        if (campo && campo.matches(':focus')) campo.blur();
    }, {capture: true, passive: true});
}
"""


def crear_tema():

    tema = gr.themes.Base(
        primary_hue="blue",
        neutral_hue="slate"
    )

    tema.set(
        body_background_fill="#edf2f7",
        body_text_color="#172b43",
        body_text_color_subdued="#475569",

        block_info_text_color="#475569",

        block_label_background_fill="transparent",
        block_label_text_color="#172b43",

        block_title_background_fill="transparent",
        block_title_text_color="#172b43",

        input_background_fill="#ffffff",
        input_background_fill_focus="#ffffff",
        input_background_fill_hover="#ffffff",

        input_border_color="#94a3b8",
        input_border_color_focus="#245d99",
        input_border_width="1px",

        block_padding="6px",
        layout_gap="7px",
        form_gap_width="7px",

        accordion_text_color="#172b43",

        button_primary_background_fill="#245d99",
        button_primary_text_color="#ffffff"
    )

    return tema


def main():

    aplicacion = crear_interfaz()

    ruta_css = Path(__file__).with_name("estilos.css")

    estilos = ruta_css.read_text(encoding="utf-8")

    aplicacion.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "127.0.0.1"),
        server_port=int(os.getenv("GRADIO_SERVER_PORT", "7860")),
        share=False,
        js=JS_PROTEGER_NUMEROS,
        footer_links=[],
        theme=crear_tema(),
        css=estilos
    )


if __name__ == "__main__":
    main()
