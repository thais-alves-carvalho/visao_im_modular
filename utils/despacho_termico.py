from pathlib import Path
import pandas as pd

# ==========================================================
# CONFIGURAÇÃO
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datafiles"


# ==========================================================
# CARREGAMENTO DOS DADOS
# ==========================================================

def carregar_despacho():

    arquivo = DATA_DIR / "df_despacho_por_usin.csv"

    df = pd.read_csv(
        arquivo,
        sep=",",
        header=0,
        encoding="utf-8-sig"
    )

    return df


# ==========================================================
# EXECUÇÃO INDIVIDUAL
# ==========================================================

if __name__ == "__main__":

    df_despacho_termico = carregar_despacho()

    print("\nPrimeiras linhas:")
    print(df_despacho_termico.head(5))

    print("\nDimensão da base:")
    print(df_despacho_termico.shape)

    print("\nColunas:")
    print(df_despacho_termico.columns.tolist())