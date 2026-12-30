"""Carregamento do PLD horário da CCEE para o portal Visão IM.

Ordem de fontes: download oficial -> CSV local oficial.
O HTTP 403 não é contornado; a base local precisa ser atualizada externamente.
"""
from io import BytesIO
from pathlib import Path
import urllib.error
import urllib.request

import pandas as pd
import streamlit as st

#api_url = 'https://dadosabertos.ccee.org.br/api/3/action/datastore_search?resource_id=3f279d6b-1069-42f7-9b0a-217b084729c4&limit=5&q=title:jones'  
#fileobj = urllib.request.urlopen(url)
#print(fileobj.read())
#    try:
#        carga_response = requests.get(api_url)
#        if carga_response.status_code == 200:
#            info = pd.DataFrame(carga_response.json())
#            dados_lista.append(info)
#        else:
#            print(f"Erro ao acessar a API para {di} - {df} e área {name}: {carga_response.status_code}")
#    except requests.RequestException as e:
#        print(f"Erro na requisição: {e}")

PLD_URL = "https://dadosabertos.ccee.org.br/api/3/action/datastore_search?resource_id=3f279d6b-1069-42f7-9b0a-217b084729c4&limit=5&q=title:jones"
PASTA_DADOS = Path(__file__).resolve().parent.parent / "datafiles"
ARQUIVO_LOCAL = PASTA_DADOS / "pld_horario_2026.csv"
COLUNAS = {"MES_REFERENCIA", "SUBMERCADO", "DIA", "HORA", "PLD_HORA"}


def _ler_csv(origem):
    """Lê CSV com ; ou , e mantém as colunas originais como texto."""
    try:
        df = pd.read_csv(origem, sep=None, engine="python", dtype=str,
                         encoding="utf-8-sig", on_bad_lines="error")
    except Exception as exc:
        raise RuntimeError(f"Falha ao interpretar CSV de PLD: {exc}") from exc
    df.columns = df.columns.str.strip().str.upper()
    faltantes = COLUNAS.difference(df.columns)
    if faltantes:
        raise RuntimeError(f"CSV de PLD sem colunas {sorted(faltantes)}; "
                           f"colunas recebidas: {list(df.columns)}")
    return df


def _baixar_ou_local():
    """Retorna (DataFrame, origem). Nunca inventa PLD."""
    try:
        request = urllib.request.Request(
            PLD_URL,
            headers={"User-Agent": "VisaoIM/1.0", "Accept": "text/csv,*/*"},
        )
        with urllib.request.urlopen(request, timeout=30) as resposta:
            conteudo = resposta.read()
        df = _ler_csv(BytesIO(conteudo))
        return df, "CCEE (download online)"
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as exc:
        motivo = f"HTTP {exc.code}" if isinstance(exc, urllib.error.HTTPError) else str(exc)
    except RuntimeError as exc:
        motivo = str(exc)

    if ARQUIVO_LOCAL.is_file():
        try:
            df = _ler_csv(ARQUIVO_LOCAL)
        except RuntimeError as exc:
            raise RuntimeError(f"Download indisponível ({motivo}) e arquivo local inválido: {exc}") from exc
        return df, f"CSV local ({ARQUIVO_LOCAL.name}); download indisponível: {motivo}"
    raise RuntimeError(
        f"Não foi possível baixar o PLD ({motivo}). "
        f"Baixe o CSV oficial pelo navegador e salve em: {ARQUIVO_LOCAL}. "
        "Sem esse arquivo, não há dados disponíveis para exibir."
    )


def _converter_numero(serie):
    """Converte formatos 123.45, 123,45, 1.234,56 e 1,234.56."""
    def parse(valor):
        if pd.isna(valor):
            return None
        s = str(valor).strip().replace(" ", "").replace("\u00a0", "")
        if not s:
            return None
        if "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
        elif "," in s:
            s = s.replace(",", ".")
        try:
            return float(s)
        except ValueError:
            return None
    return pd.to_numeric(serie.map(parse), errors="coerce")


@st.cache_data(ttl=3600, show_spinner=False)
def _carregar_pld_com_origem(mes_referencia):
    df, origem = _baixar_ou_local()
    df = df[df["MES_REFERENCIA"].astype(str).str.strip() == mes_referencia].copy()
    if df.empty:
        raise RuntimeError(
            f"A fonte {origem} não contém registros para {mes_referencia}. "
            "Atualize o CSV local ou confira a publicação da CCEE."
        )
    dia = pd.to_datetime(df["DIA"].str.strip(), format="%d/%m/%Y", errors="coerce")
    hora = pd.to_numeric(df["HORA"], errors="coerce")
    periodo = pd.to_numeric(df["PERIODO_COMERCIALIZACAO"], errors="coerce") if "PERIODO_COMERCIALIZACAO" in df else None
    # Na CCEE, PERIODO_COMERCIALIZACAO é ordinal mensal 1..N. Preferimos
    # construir o timestamp a partir dele para evitar ambiguidade em HORA.
    if periodo is not None and periodo.notna().all() and (periodo >= 1).all():
        primeiro_dia = pd.to_datetime(mes_referencia + "01", format="%Y%m%d")
        data_hora = primeiro_dia + pd.to_timedelta(periodo - 1, unit="h")
        # Consistência: data derivada do período deve concordar com DIA.
        inconsistentes = dia.notna() & (data_hora.dt.normalize() != dia)
        if inconsistentes.any():
            raise RuntimeError("DIA e PERIODO_COMERCIALIZACAO não são consistentes no CSV.")
    else:
        validas = hora.dropna()
        if validas.empty:
            raise RuntimeError("Coluna HORA sem valores válidos.")
        if (validas >= 1).all() and (validas <= 24).all():
            hora_inicio = hora - 1
        elif (validas >= 0).all() and (validas <= 23).all():
            hora_inicio = hora
        else:
            raise RuntimeError("Coluna HORA fora dos intervalos 0-23 ou 1-24.")
        data_hora = dia + pd.to_timedelta(hora_inicio, unit="h")

    resultado = pd.DataFrame({
        "data_hora": data_hora,
        "subsistema": df["SUBMERCADO"].astype(str).str.strip().str.upper(),
        "pld": _converter_numero(df["PLD_HORA"]),
    })
    resultado["subsistema"] = resultado["subsistema"].replace({"SUDESTE": "SE", "SUDESTE/CENTRO-OESTE": "SE"})
    resultado = resultado.dropna(subset=["data_hora", "pld"])
    if resultado.empty:
        raise RuntimeError("PLD sem registros válidos após conversão.")
    if resultado.duplicated(["data_hora", "subsistema"]).any():
        raise RuntimeError("Existem registros duplicados por hora e submercado; confira o CSV.")
    return resultado.sort_values(["data_hora", "subsistema"]).reset_index(drop=True), origem


def carregar_pld_mes_atual():
    """Interface preservada para views/pld.py: data_hora, subsistema, pld."""
    mes = pd.Timestamp.now(tz="America/Sao_Paulo").strftime("%Y%m")
    dados, origem = _carregar_pld_com_origem(mes)
    if origem.startswith("CSV local"):
        st.warning(f"PLD carregado de {origem}. Verifique a atualização do arquivo.")
    return dados
