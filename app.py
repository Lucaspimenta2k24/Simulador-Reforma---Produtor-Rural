"""Simulador da Reforma Tributária — Produtor Rural (IBS + CBS), versão Streamlit.

É o mesmo simulador publicado, em simulador_component/index.html.
Os cálculos rodam no navegador, dentro do componente, então o servidor só entrega a página.

Como rodar:
    pip install -r requirements.txt
    streamlit run app.py
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Simulador da Reforma Tributária — Produtor Rural",
    page_icon="🌾",
    layout="wide",
)

# Remove o cabeçalho, o rodapé e as margens do Streamlit, para a página
# aparecer como na versão publicada.
st.markdown(
    """
    <style>
    header, footer, #MainMenu,
    [data-testid="stHeader"], [data-testid="stBottom"] { display: none !important; }
    .block-container, [data-testid="stMainBlockContainer"], [data-testid="stMain"] {
        padding: 0 !important;
        max-width: 100% !important;
    }
    [data-testid="stVerticalBlock"] { gap: 0 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

simulador = components.declare_component(
    "simulador_reforma_produtor_rural",
    path=str(Path(__file__).parent / "simulador_component"),
)

simulador(key="simulador_reforma_produtor_rural")
