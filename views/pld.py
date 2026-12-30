"""Visualizações do PLD horário."""
import re

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data.pld import carregar_pld_mes_atual


CENTROS_SUBSISTEMAS = {
    "N": (-3.5, -60.0),
    "NORTE": (-3.5, -60.0),
    "NE": (-8.5, -39.5),
    "NORDESTE": (-8.5, -39.5),
    "SE": (-19.5, -44.0),
    "SECO": (-19.5, -44.0),
    "SUDESTE": (-19.5, -44.0),
    "SUDESTE/CENTRO-OESTE": (-19.5, -44.0),
    "SUDESTE/CENTRO OESTE": (-19.5, -44.0),
    "S": (-27.5, -51.0),
    "SUL": (-27.5, -51.0),
}


def _coordenadas_subsistema(nome):
    chave = re.sub(r"[^A-Z]", "", str(nome).upper())
    for subsistema, coordenadas in CENTROS_SUBSISTEMAS.items():
        if chave == re.sub(r"[^A-Z]", "", subsistema):
            return coordenadas
    return None


def renderizar():
    st.title("PLD Horário | CCEE")
    st.caption("Valores publicados no conjunto de dados abertos da CCEE.")
    st.markdown(
        "[Fonte: conjunto PLD Horário da CCEE]"
        "(https://dadosabertos.ccee.org.br/dataset/pld_horario)"
    )

    try:
        pld = carregar_pld_mes_atual()
    except RuntimeError as exc:
        st.error(str(exc))
        return

    subsistemas = sorted(pld["subsistema"].dropna().unique().tolist())
    selecionados = st.multiselect(
        "Subsistema",
        subsistemas,
        default=subsistemas,
    )
    filtrado = pld[pld["subsistema"].isin(selecionados)].copy()
    if filtrado.empty:
        st.info("Selecione ao menos um subsistema para visualizar o PLD.")
        return

    media = filtrado["pld"].mean()
    maximo = filtrado["pld"].max()
    minimo = filtrado["pld"].min()
    col1, col2, col3 = st.columns(3)
    col1.metric("PLD médio no mês", f"R$ {media:,.2f}/MWh")
    col2.metric("PLD máximo", f"R$ {maximo:,.2f}/MWh")
    col3.metric("PLD mínimo", f"R$ {minimo:,.2f}/MWh")

    st.subheader("PLD mais recente por subsistema")
    ultimos = (
        filtrado.sort_values("data_hora")
        .groupby("subsistema", as_index=False)
        .tail(1)
        .copy()
    )
    ultimos["coordenadas"] = ultimos["subsistema"].map(_coordenadas_subsistema)
    sem_coordenadas = ultimos[ultimos["coordenadas"].isna()]["subsistema"].tolist()
    ultimos = ultimos[ultimos["coordenadas"].notna()].copy()

    if ultimos.empty:
        st.warning(
            "Não reconheci os nomes dos subsistemas para posicioná-los no mapa."
        )
    else:
        ultimos["latitude"] = ultimos["coordenadas"].map(lambda ponto: ponto[0])
        ultimos["longitude"] = ultimos["coordenadas"].map(lambda ponto: ponto[1])
        mapa = go.Figure()
        mapa.add_trace(
            go.Choropleth(
                locations=["BRA"],
                z=[1],
                locationmode="ISO-3",
                colorscale=[[0, "#eaf1f5"], [1, "#eaf1f5"]],
                showscale=False,
                marker_line_color="white",
                marker_line_width=1,
                hoverinfo="skip",
                showlegend=False,
            )
        )
        mapa.add_trace(
            go.Scattergeo(
                lat=ultimos["latitude"],
                lon=ultimos["longitude"],
                text=ultimos["subsistema"],
                mode="markers+text",
                textposition="top center",
                customdata=ultimos[["pld", "data_hora"]].to_numpy(),
                marker={
                    "size": 18,
                    "color": ultimos["pld"],
                    "colorscale": "RdYlBu_r",
                    "showscale": True,
                    "colorbar": {"title": "R$/MWh"},
                    "line": {"color": "white", "width": 1},
                },
                hovertemplate=(
                    "%{text}<br>PLD: R$ %{customdata[0]:,.2f}/MWh"
                    "<br>Data/hora: %{customdata[1]|%d/%m/%Y %H:%M}"
                    "<extra></extra>"
                ),
                showlegend=False,
            )
        )
        mapa.update_geos(
            scope="south america",
            showland=True,
            landcolor="#f4f6f8",
            showocean=True,
            oceancolor="white",
            showcountries=True,
            countrycolor="#aab4be",
            center={"lat": -14, "lon": -53},
            lataxis_range=[-35, 7],
            lonaxis_range=[-75, -32],
        )
        mapa.update_layout(
            height=480,
            margin={"l": 0, "r": 0, "t": 10, "b": 0},
            geo={"bgcolor": "white"},
        )
        st.plotly_chart(mapa, use_container_width=True)
        st.caption(
            "Os marcadores indicam a posição aproximada de cada subsistema; "
            "não representam limites geográficos oficiais."
        )
        if sem_coordenadas:
            st.warning(
                "Subsistemas sem posição no mapa: " + ", ".join(sem_coordenadas)
            )

    figura = px.line(
        filtrado,
        x="data_hora",
        y="pld",
        color="subsistema",
        labels={
            "data_hora": "Data e hora",
            "pld": "PLD (R$/MWh)",
            "subsistema": "Subsistema",
        },
        title="PLD horário do mês corrente",
    )
    figura.update_layout(hovermode="x unified")
    st.plotly_chart(figura, use_container_width=True)
    st.dataframe(
        filtrado.sort_values(["data_hora", "subsistema"], ascending=[False, True]),
        hide_index=True,
        use_container_width=True,
    )
    st.download_button(
        "Baixar PLD filtrado (CSV)",
        filtrado.to_csv(index=False).encode("utf-8-sig"),
        file_name="pld_horario_mes_atual.csv",
        mime="text/csv",
    )
