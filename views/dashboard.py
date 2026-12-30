import pandas as pd
import streamlit as st

from views.sidebar import render_sidebar
from views.balanco import render_balanco
from views.carga import render_carga


def render_dashboard(
    carga,
    dessem
):

    subsistema, dias_hist = (
        render_sidebar(carga)
    )

    carga_f = carga[
        carga["cod_areacarga"]
        == subsistema
    ].copy()

    ultima = (
        carga_f["data_hora"]
        .max()
    )

    carga_f = carga_f[
        carga_f["data_hora"]
        >= ultima -
        pd.Timedelta(days=dias_hist)
    ]

    st.title(
        "⚡ Visão IM | Balanço de Potência Curto Prazo"
    )

    col_esq, col_centro, col_dir = (
        st.columns([1,4,1])
    )

    with col_centro:
        render_balanco(
            carga_f,
            dessem
        )

    with col_dir:

        st.markdown(
            '<div class="titulo-box">Resumo</div>',
            unsafe_allow_html=True
        )

        st.metric(
            "Carga Atual",
            f"{carga_f['val_cargaglobal'].dropna().iloc[-1]:,.0f}"
        )

        st.metric(
            "Pico",
            f"{carga_f['val_cargaglobal'].max():,.0f}"
        )

        st.metric(
            "Vale",
            f"{carga_f['val_cargaglobal'].min():,.0f}"
        )

        st.metric(
            "Média",
            f"{carga_f['val_cargoglobal'].mean():,.0f}"
            if "val_cargoglobal" in carga_f.columns
            else
            f"{carga_f['val_cargaglobal'].mean():,.0f}"
        )

    st.markdown("---")

    render_carga(
        carga_f,
        dessem
    )