"""Pagina Streamlit. Importe renderizar() a partir da navegacao existente."""
import streamlit as st
import pandas as pd
import plotly.express as px
from data.cad_term import carregar_cadastro, resumo_cadastro, resumo_combustivel, alertas_qualidade, carregar_unidades

@st.cache_data(show_spinner=False)
def _dados():
    return carregar_cadastro()

def renderizar():
    st.title('Térmicas | Cadastro e operação')
    st.caption('Cadastro técnico e econômico. Potências cadastrais não equivalem à disponibilidade ou ao despacho diário.')
    try:
        base = _dados()
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        return
    combustiveis = sorted(base['COMB_STD'].dropna().unique().tolist())
    escolhas = st.multiselect('Combustível', combustiveis, default=combustiveis)
    nome = st.text_input('Buscar usina')
    df = base[base['COMB_STD'].isin(escolhas)].copy()
    if nome:
        df = df[df['NOME'].astype(str).str.contains(nome, case=False, regex=False, na=False)]
    cadastro, despacho, qualidade = st.tabs(['Cadastro', 'Despacho', 'Qualidade dos dados'])
    with cadastro:
        k = resumo_cadastro(df)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric('Usinas', k['usinas'])
        c2.metric('Potência cadastral (MW)', f"{k['potencia_mw']:,.0f}")
        c3.metric('Sem CVU', k['sem_cvu'])
        c4.metric('Sem rampa', k['sem_rampa'])
        resumo = resumo_combustivel(df)
        if not resumo.empty:
            st.plotly_chart(px.bar(resumo, x='COMB_STD', y='potencia_mw', title='Potência cadastral por combustível (MW)'), use_container_width=True)
        colunas = [c for c in ['NUM','NOME','COMB_STD','POT','CVU_FINAL','CVU_FINAL_FONTE','RAMP_RATE','N_UNID','POT_DESSEM','POT_MIN_DESSEM','UP_TIME','DOWN_TIME','classificacao_flex'] if c in df]
        st.dataframe(df[colunas], hide_index=True, use_container_width=True)
        st.download_button('Baixar cadastro filtrado', df.to_csv(index=False).encode('utf-8-sig'), 'cadastro_termicas.csv', 'text/csv')
        st.subheader('Detalhamento da usina')
        if not df.empty:
            cod = st.selectbox('Usina', df['NUM'].astype(str) + ' | ' + df['NOME'].astype(str))
            selecionada = df.loc[df['NUM'].astype(str) == cod.split(' | ')[0]].iloc[0]
            st.dataframe(pd.DataFrame({'Campo': selecionada.index, 'Valor': selecionada.values}), hide_index=True, use_container_width=True)
            try:
                unidades = carregar_unidades()
                detalhe = unidades[unidades['NUM'] == selecionada['NUM']]
                if not detalhe.empty:
                    st.caption('Registros de configuração DESSEM: não somar POT_MAX sem verificar se representam estados acumulados.')
                    st.dataframe(detalhe, hide_index=True, use_container_width=True)
            except FileNotFoundError:
                pass
    with despacho:
        st.info('Estrutura preparada. Para calcular despacho por modalidade, é necessário importar uma base diária de programação com data, código da usina, subsistema, modalidade e MWmed. O PDF REPDOE é referência visual, não uma série histórica estruturada.')
        st.markdown('**Visões previstas:** geração por modalidade e subsistema; ranking por usina; comparação programado x realizado; evolução diária; CVU da programação x cadastro.')
    with qualidade:
        st.caption('Alertas indicam necessidade de revisão, não necessariamente erro cadastral.')
        st.dataframe(alertas_qualidade(df), hide_index=True, use_container_width=True)
