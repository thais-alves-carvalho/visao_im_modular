from matplotlib.pylab import size


COR_PRINCIPAL = "#008C95"
COR_BORDA = "#1a6f73"

CSS = f"""
<style>

.main {{
    background-color: #f4f4f4;
}}

.card {{
    background-color: white;
    border: 1px solid #d9d9d9;
    border-radius: 8px;
    padding: 10px;
}}

.titulo-box {{
    background-color: {COR_PRINCIPAL};
    color: white;
    text-align: center;
    padding: 6px;
    font-weight: bold;
    border-radius: 4px;
}}

.painel {{
    background: white;
    border: 2px solid {COR_BORDA};
    border-radius: 20px;
    padding: 15px;
}}

    /* ---------- Filtros globais – fonte menor ---------- */
    div[data-testid="stWidgetLabel"] label {{
        font-size: 0.80rem !important;
    }}

    /* Texto dentro do selectbox */
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {{
        font-size: 0.80rem !important;
    }}

    /* Valores do slider */
    div[data-testid="stSlider"] div[data-testid="stTickBarMin"],
    div[data-testid="stSlider"] div[data-testid="stTickBarMax"],
    div[data-testid="stSlider"] div[data-testid="stThumbValue"] {{
        font-size: 0.80rem !important;
    }}

</style>
"""