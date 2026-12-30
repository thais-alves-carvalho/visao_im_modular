def criar_estatisticas_horarias(df):

    return (
        df
        .groupby("hora")
        ["val_cargaglobal"]
        .agg(
            Minimo="min",
            Media="mean",
            Maximo="max",
            P10=lambda x:x.quantile(
                0.10
            ),
            P50=lambda x:x.quantile(
                0.50
            ),
            P90=lambda x:x.quantile(
                0.90
            )
        )
        .reset_index()
    )