import pandas as pd


def gerar_media_diaria(
    real_7d,
    prev_7d
):

    real_media = (
        real_7d
        .assign(
            Dia=lambda x:
            x["data_hora"]
            .dt.strftime(
                "%d/%m"
            )
        )
        .groupby("Dia")
        ["val_cargaglobal"]
        .mean()
    )

    prev_media = (
        prev_7d
        .assign(
            Dia=lambda x:
            x["data_hora"]
            .dt.strftime(
                "%d/%m"
            )
        )
        .groupby("Dia")
        ["val_previsaocarga"]
        .mean()
    )

    serie = (
        pd.concat(
            [real_media, prev_media]
        )
        .sort_index()
    )

    return pd.DataFrame(
        [serie.values],
        columns=serie.index,
        index=["Carga Média"]
    )


def gerar_pico_diario(
    real_7d,
    prev_7d
):

    real_pico = (
        real_7d
        .assign(
            Dia=lambda x:
            x["data_hora"]
            .dt.strftime(
                "%d/%m"
            )
        )
        .groupby("Dia")
        ["val_cargaglobal"]
        .max()
    )

    prev_pico = (
        prev_7d
        .assign(
            Dia=lambda x:
            x["data_hora"]
            .dt.strftime(
                "%d/%m"
            )
        )
        .groupby("Dia")
        ["val_previsaocarga"]
        .max()
    )

    serie = (
        pd.concat(
            [real_pico, prev_pico]
        )
        .sort_index()
    )

    return pd.DataFrame(
        [serie.values],
        columns=serie.index,
        index=["Carga Máxima"]
    )