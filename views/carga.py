import streamlit as st
import pandas as pd
from utils.statistics import criar_estatisticas_horarias
import plotly.graph_objects as go


def render_carga(carga_f, dessem):

    # ==========================================================
    # PREPARAÇÃO DOS DADOS
    # ==========================================================

    real = carga_f.copy()
    real["dia"] = real["data_hora"].dt.date
    real["hora"] = real["data_hora"].dt.hour + real["data_hora"].dt.minute / 60

    prev = dessem.copy()
    prev["dia"] = prev["data_hora"].dt.date
    prev["hora"] = prev["data_hora"].dt.hour + prev["data_hora"].dt.minute / 60

    stats = criar_estatisticas_horarias(real)

    # ==========================================================
    # 4 MÉTRICAS NO TOPO
    # ==========================================================

    # Pico realizado por dia
    pico_real = (
        real.groupby("dia")["val_cargaglobal"]
        .max()
        .reset_index()
        .sort_values("dia")
    )
    pico_real_valido = pico_real[pico_real["val_cargaglobal"] > 0]
    ultimo_real = pico_real_valido.iloc[-1] if not pico_real_valido.empty else None

    # Pico previsto por dia
    pico_prev = (
        prev.groupby("dia")["val_previsaocarga"]
        .max()
        .reset_index()
        .sort_values("dia")
    )
    proximo_prev = pico_prev.iloc[0] if not pico_prev.empty else None

    # Média DESSEM por dia
    media_dessem = (
        prev.groupby("dia")["val_previsaocarga"]
        .mean()
        .reset_index()
        .sort_values("dia")
    )
    media_prox = media_dessem.iloc[0] if not media_dessem.empty else None

    # ---- Métricas ----
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        if ultimo_real is not None:
            dia_r = pd.Timestamp(ultimo_real["dia"]).strftime("%d/%m")
            st.metric(
                f"Pico Realizado — {dia_r}",
                f"{ultimo_real['val_cargaglobal']:,.0f} MW"
            )
        else:
            st.metric("Pico Realizado", "N/D")

    with m2:
        if proximo_prev is not None:
            dia_p = pd.Timestamp(proximo_prev["dia"]).strftime("%d/%m")
            st.metric(
                f"Pico Previsto — {dia_p}",
                f"{proximo_prev['val_previsaocarga']:,.0f} MW"
            )
        else:
            st.metric("Pico Previsto", "N/D")

    with m3:
        if media_prox is not None:
            dia_m = pd.Timestamp(media_prox["dia"]).strftime("%d/%m")
            st.metric(
                f"Média DESSEM — {dia_m}",
                f"{media_prox['val_previsaocarga']:,.0f} MW"
            )
        else:
            st.metric("Média DESSEM", "N/D")

    with m4:
        if ultimo_real is not None and proximo_prev is not None:
            delta = (
                proximo_prev["val_previsaocarga"]
                - ultimo_real["val_cargaglobal"]
            )
            st.metric(
                "Δ Pico (Prev − Real)",
                f"{proximo_prev['val_previsaocarga']:,.0f} MW",
                delta=f"{delta:+,.0f} MW"
            )
        else:
            st.metric("Δ Pico", "N/D")

    st.markdown("---")

    # ==========================================================
    # GRÁFICO DE CARGA (seu código existente)
    # ==========================================================

    st.header("Carga")
    c1, c2 = st.columns(2)

    with c1:
        dia_prev = st.selectbox(
            "Dia PrevCargaDESSEM",
            sorted(prev["dia"].unique(), reverse=True)
        )

    with c2:
        dia_real = st.selectbox(
            "Dia Histórico",
            sorted(real["dia"].unique(), reverse=True)
        )

    base_prev = prev[prev["dia"] == dia_prev].sort_values("hora")
    base_real = real[real["dia"] == dia_real].sort_values("hora")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=stats["hora"], y=stats["P90"],
            line=dict(width=0), showlegend=False
        )
    )

    fig.add_trace(
        go.Scatter(
            x=stats["hora"], y=stats["P10"],
            fill="tonexty",
            fillcolor="rgba(150,150,150,0.25)",
            line=dict(width=0),
            name="Faixa P10-P90"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=stats["hora"], y=stats["Media"],
            name="Média Histórica",
            line=dict(color="black", width=2)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=base_real["hora"], y=base_real["val_cargaglobal"],
            name=f"Realizado {dia_real}",
            line=dict(color="royalblue", width=3)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=base_prev["hora"], y=base_prev["val_previsaocarga"],
            name=f"DESSEM {dia_prev}",
            line=dict(color="red", width=3, dash="dash")
        )
    )

    fig.update_layout(
        height=650,
        hovermode="x unified",
        xaxis_title="Hora",
        yaxis_title="Carga (MW)"
    )

    st.plotly_chart(fig, use_container_width=True)