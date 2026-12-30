import streamlit as st


def render_sidebar(carga):

    with st.sidebar:

        st.header("Entradas")

        subsistema = st.selectbox(
            "Subsistema",
            sorted(
                carga["cod_areacarga"]
                .unique()
            )
        )

        dias_hist = st.slider(
            "Histórico",
            7,
            120,
            60
        )

        st.markdown("---")

        st.metric(
            "Eólica",
            "WEOL P50"
        )

        st.metric(
            "Solar",
            "P90"
        )

        st.metric(
            "Carga",
            "PrevCargaDESSEM"
        )

    return (
        subsistema,
        dias_hist
    )