import pandas as pd
import streamlit as st
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datafiles"


def localizar_dessem():

    # Busca os arquivos disponíveis
    arquivos = sorted(
        DATA_DIR.glob("PrevCargaDESSEM_SECO_*.csv")
    )

    if not arquivos:
        raise FileNotFoundError(
            f"Nenhum arquivo DESSEM encontrado em {DATA_DIR}"
        )

    # Seleciona o arquivo mais recente pela data no nome
    return arquivos[-1]


@st.cache_data
def _ler_dessem(caminho_arquivo, data_modificacao):

    df = pd.read_csv(
        caminho_arquivo,
        sep=";"
    )

    df["data_hora"] = pd.to_datetime(
        df["din_referencia"],
        dayfirst=True
    )

    df["val_previsaocarga"] = (
        df["val_previsaocarga"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    return df


def carregar_dessem():

    # Localiza o arquivo atualizado a cada chamada
    arquivo_atual = localizar_dessem()

    # Identifica alterações no arquivo para invalidar o cache
    data_modificacao = arquivo_atual.stat().st_mtime_ns

    return _ler_dessem(
        str(arquivo_atual),
        data_modificacao
    )