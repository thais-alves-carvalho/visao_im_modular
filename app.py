import streamlit as st
import pandas as pd

from streamlit_option_menu import option_menu

from assets.styles import CSS

from data.carga import carregar_carga
from data.dessem import carregar_dessem

from views.balanco import render_balanco
from views.carga import render_carga
from views.eolica import render_eolica
from views.termicas import renderizar as render_termicas
from views.documentacao import renderizar as render_documentacao
from views.pld import renderizar as render_pld
#from views.hidro import render_hidro
#from views.flexibilidade import render_flexibilidade

# ==========================================================
# CONFIGURAÇÃO
# ==========================================================

st.set_page_config(
    page_title="Visão IM",
    page_icon="⚡",
    layout="wide"
)

st.markdown(
    CSS,
    unsafe_allow_html=True
)

# ==========================================================
# CABEÇALHO
# ==========================================================

st.title(
    "⚡ Visão IM | Balanço de Potência Curto Prazo"
)

# ==========================================================
# MENU HORIZONTAL
# ==========================================================

pagina = option_menu(
    menu_title=None,
    options=[
        "Visão Geral",
        "Carga",
        "Eólica",
        "Térmicas",
        "Hidro",
        "Flexibilidade",
        "PLD Horário",
        "Documentação"
    ],
    icons=[
        "house",
        "lightning-charge",
        "wind",
        "fire",
        "droplet",
        "graph-up",
        "currency-dollar",
        "book"
    ],
    orientation="horizontal",
    default_index=0,
)

# ==========================================================
# DADOS
# ==========================================================

carga = carregar_carga()
dessem = carregar_dessem()

# ==========================================================
# FILTROS GLOBAIS
# ==========================================================
col1, col2 = st.columns(2)

# Lista ordenada dos subsistemas
subsistemas = sorted(carga["cod_areacarga"].unique())
    
# Índice do "SECO" (fallback para 0 se não existir)
idx_seco = (
        subsistemas.index("SECO")
        if "SECO" in subsistemas
        else 0
    )

#with st.sidebar:
with col1:
    subsistema = st.selectbox(
        "Subsistema",
        subsistemas,
        index=idx_seco
    )


with col2:
    dias_hist = st.slider(
        "Histórico (dias)",
        7,
        120,
        60
    )

# ==========================================================
# BASE FILTRADA
# ==========================================================

carga_f = (
    carga[
        carga["cod_areacarga"]
        == subsistema
    ]
    .copy()
)

ultima_data = (
    carga_f["data_hora"]
    .max()
)

carga_f = carga_f[
    carga_f["data_hora"]
    >= ultima_data
    - pd.Timedelta(days=dias_hist)
]


# ==========================================================
# ROTEAMENTO
# ==========================================================

if pagina == "Visão Geral":

    render_balanco(
        carga=carga,
        carga_f=carga_f,
        dessem=dessem
    )

elif pagina == "Carga":

    render_carga(
        carga_f=carga_f,
        dessem=dessem
    )

elif pagina == "Eólica":

    render_eolica()

elif pagina == "Térmicas":

    render_termicas()

elif pagina == "Hidro":

    st.info("Em desenvolvimento")

elif pagina == "Flexibilidade":

    st.info("Em desenvolvimento")
elif pagina == "PLD Horário":
    render_pld()
elif pagina == "Documentação":
    render_documentacao()
