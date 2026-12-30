"""Leitura e tratamento do cadastro termico. Coloque este modulo em data/."""
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent


def _arquivo(nome):
    for pasta in (BASE.parent / 'datafiles', BASE / 'datafiles', BASE, BASE / 'raw', BASE.parent):
        p = pasta / nome
        if p.exists():
            return p
    raise FileNotFoundError(f'Arquivo {nome} nao encontrado. Coloque-o em datafiles/.')


def carregar_cadastro(completo=True):
    """Uma linha por codigo NUM; preserva campos originais e cria indicadores seguros."""
    if completo:
        try:
            df = pd.read_excel(_arquivo('base_termica_LIMPA_FINAL_v2.xlsx'), sheet_name='BASE_TERMICA', engine='openpyxl')
        except FileNotFoundError:
            df = pd.read_csv(_arquivo('base_termica_reduzida_v2.csv'))
    else:
        df = pd.read_csv(_arquivo('base_termica_reduzida_v2.csv'))
    df.columns = df.columns.str.strip()
    df['NUM'] = pd.to_numeric(df['NUM'], errors='coerce').astype('Int64')
    if df['NUM'].isna().any() or df['NUM'].duplicated().any():
        raise ValueError('Cadastro contem NUM nulo ou duplicado.')
    for c in ['POT','POT_DESSEM','POT_MIN_DESSEM','RAMP_RATE','N_UNID','UP_TIME','DOWN_TIME','CVU_FINAL']:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors='coerce').replace([np.inf,-np.inf], np.nan)
    df['POT_CADASTRO_MW'] = df['POT'].where(df['POT'] > 0)
    df['CVU_ANALISE_R_MWH'] = df['CVU_FINAL']
    df['FAIXA_OPERATIVA_MW'] = (df['POT_DESSEM'] - df['POT_MIN_DESSEM']).where(
        (df['POT_DESSEM'] >= df['POT_MIN_DESSEM']) & df['POT_DESSEM'].notna())
    df['FLAG_SEM_CVU'] = df['CVU_FINAL'].isna()
    df['FLAG_POT_ZERO'] = df['POT'].fillna(0).eq(0)
    df['FLAG_SEM_RAMP'] = df['RAMP_RATE'].isna()
    df['FLAG_POT_DIVERGENTE'] = (df['POT_DESSEM'] > df['POT'] * 1.05).fillna(False)
    return df


def carregar_unidades():
    df = pd.read_excel(_arquivo('base_termica_LIMPA_FINAL_v2.xlsx'), sheet_name='UNIDADES_DESSEM', engine='openpyxl')
    df.columns = df.columns.str.strip()
    return df


def resumo_cadastro(df):
    return {'usinas': int(df['NUM'].nunique()),
            'potencia_mw': float(df['POT_CADASTRO_MW'].sum()),
            'sem_cvu': int(df['FLAG_SEM_CVU'].sum()),
            'sem_rampa': int(df['FLAG_SEM_RAMP'].sum())}


def resumo_combustivel(df):
    return df.groupby('COMB_STD', dropna=False).agg(
        usinas=('NUM','nunique'), potencia_mw=('POT_CADASTRO_MW','sum'),
        cvu_mediano=('CVU_ANALISE_R_MWH','median')).reset_index()


def alertas_qualidade(df):
    cols = ['NUM','NOME','COMB_STD','POT','POT_DESSEM','CVU_FINAL',
            'FLAG_SEM_CVU','FLAG_POT_ZERO','FLAG_SEM_RAMP','FLAG_POT_DIVERGENTE']
    flags = ['FLAG_SEM_CVU','FLAG_POT_ZERO','FLAG_SEM_RAMP','FLAG_POT_DIVERGENTE']
    return df.loc[df[flags].any(axis=1), [c for c in cols if c in df.columns]].copy()
