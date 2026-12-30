import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd


def calcular_folga_monitorada(carga):

    carga["dia"] = carga["data_hora"].dt.date

    pico_diario = (
        carga
        .groupby(["dia", "cod_areacarga"])
        ["val_cargaglobal"]
        .max()
        .reset_index()
    )

    resultado = []

    for dia, grupo in pico_diario.groupby("dia"):

        mes = dia.month

        seco = grupo.loc[
            grupo["cod_areacarga"] == "SECO",
            "val_cargaglobal"
        ].sum()

        sul = grupo.loc[
            grupo["cod_areacarga"] == "S",
            "val_cargaglobal"
        ].sum()

        ne = grupo.loc[
            grupo["cod_areacarga"] == "NE",
            "val_cargaglobal"
        ].sum()

        norte = grupo.loc[
            grupo["cod_areacarga"] == "N",
            "val_cargaglobal"
        ].sum()

        if mes in [2, 3, 4, 5, 6, 7]:
            referencia = seco + sul + ne + norte
            situacao = "Exportador"
        else:
            referencia = seco + sul
            situacao = "Importador"

        folga = referencia * 0.05

        resultado.append({
            "dia": dia,
            "situacao": situacao,
            "referencia": referencia,
            "folga": folga
        })

    return pd.DataFrame(resultado)


if __name__ == "__main__":

    from data.carga import carregar_carga

    carga = carregar_carga()
    folga = calcular_folga_monitorada(carga)

    print(folga.tail(10))
    print(f"\nÚltimo dia: {folga['dia'].max()}")
    print(f"Folga: {folga.loc[folga['dia'].idxmax(), 'folga']:,.0f} MW")