import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.folga import (
    calcular_folga_monitorada
)
#from views import carga

def render_balanco(
    carga,
    carga_f,
    dessem
):

    # ==========================================================
    # FOLGA — calcula primeiro para exibir a métrica no topo
    # ==========================================================

    folga = calcular_folga_monitorada(carga)

    # Último dia com dados válidos (folga > 0)
    folga_valida = folga[folga["folga"] > 0].sort_values("dia")
    ultimo = folga_valida.iloc[-1]
    dia_str = pd.Timestamp(ultimo["dia"]).strftime("%d/%m")

    # ---- 4 métricas no topo ----
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric(
            f"Folga — {dia_str}",
            f"{ultimo['folga']:,.0f} MW"
        )

    with m2:
        st.metric(
            "Situação",
            ultimo["situacao"]
        )

    with m3:
        st.metric(
            "Pico Referência",
            f"{ultimo['referencia']:,.0f} MW"
        )

    with m4:
        if len(folga_valida) >= 2:
            penultimo = folga_valida.iloc[-2]
            delta = ultimo["folga"] - penultimo["folga"]
            st.metric(
                "Δ Folga",
                f"{ultimo['folga']:,.0f} MW",
                delta=f"{delta:+,.0f} MW"
            )
        else:
            st.metric("Δ Folga", "N/D")
    st.markdown("---")
    # ==========================================================
    # CENÁRIO DETERMINÍSTICO
    # ==========================================================    
    st.markdown('<div class="titulo-box">Cenário Determinístico</div>',unsafe_allow_html=True)
    fim_real=carga_f["data_hora"].max(); inicio_real=fim_real-pd.Timedelta(days=7)
    real_7d=carga_f[carga_f["data_hora"]>=inicio_real]
    inicio_prev=dessem["data_hora"].min(); fim_prev=inicio_prev+pd.Timedelta(days=7)
    prev_7d=dessem[(dessem["data_hora"]>=inicio_prev)&(dessem["data_hora"]<=fim_prev)]
    fig=go.Figure(); 
    fig.add_scatter(x=real_7d["data_hora"],y=real_7d["val_cargaglobal"],name='Realizado'); 
    fig.add_scatter(x=prev_7d["data_hora"],y=prev_7d["val_previsaocarga"],name='PrevCargaDESSEM')

     # Margens menores → gráfico menos espaçado
    fig.update_layout(
        margin=dict(l=40, r=20, t=30, b=30),
        height=300,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    st.plotly_chart(fig,use_container_width=True)

    # ==========================================================
    # GRÁFICO DE FOLGA
    # ==========================================================

    folga = calcular_folga_monitorada(
        carga
    )
    fig_folga = go.Figure()

    fig_folga.add_trace(

        go.Bar(
            x=folga["dia"],
            y=folga["folga"],
            name="Folga Monitorada"
        )
    )

    fig_folga.update_layout(

        title="Folga de Potência Monitorada",

        xaxis_title="Dia",

        yaxis_title="MW",

        height=300
    )

    st.plotly_chart(
        fig_folga,
        use_container_width=True
    )

    #st.metric(
    #    "Folga Hoje",
    #    f"{folga.iloc[-1]['folga']:,.0f} MW"
    #)

