import pandas as pd
import streamlit as st
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ARQ_CARGA = (
    BASE_DIR /
    "datafiles" /
    "carga_global_sin.csv"
)

@st.cache_data
def carregar_carga():

    df = pd.read_csv(
        ARQ_CARGA,
        low_memory=False
    )

    df["data_hora"] = (
        pd.to_datetime(
            df["din_referenciautc"],
            utc=True
        )
        .dt.tz_convert(
            "America/Sao_Paulo"
        )
        .dt.tz_localize(
            None
        )
    )

    df["val_cargaglobal"] = (
        pd.to_numeric(
            df["val_cargaglobal"],
            errors="coerce"
        )
    )

    df.loc[
        df["val_cargaglobal"] <= 0,
        "val_cargaglobal"
    ] = pd.NA

    return df