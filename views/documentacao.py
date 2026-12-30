"""Pagina de documentacao do dashboard."""
import streamlit as st

def renderizar():
    st.title('Documentação | Inteligência de Mercado')
    st.markdown('''### Objetivo
Acompanhar o balanço de potência e as condições operativas do SIN, com rastreabilidade das fontes e premissas.

### Módulo Térmicas
- **Cadastro:** `base_termica_LIMPA_FINAL_v2.xlsx`, aba `BASE_TERMICA`, com fallback para `base_termica_reduzida_v2.csv`.
- **Unidades:** aba `UNIDADES_DESSEM`, consultada apenas no detalhamento da usina.
- **Identificador:** `NUM`, código utilizado para relacionar cadastro e programação quando a origem permitir.
- **Potência cadastral:** `POT`, em MW; valores nulos ou zero não entram no somatório.
- **CVU de análise:** `CVU_FINAL`, em R$/MWh, com rastreio por `CVU_FINAL_FONTE`. Não equivale automaticamente ao CVU vigente do REPDOE.
- **Rampa:** `RAMP_RATE`; preservar unidade e método de cálculo da base de origem antes de comparar usinas.
- **Faixa operativa:** `POT_DESSEM - POT_MIN_DESSEM`, apenas quando ambos existem e são coerentes.
- **Classificação:** `classificacao_flex` representa a origem/critério cadastral informado, não uma medida universal de flexibilidade.

### Módulo PLD Horário
- **Fonte:** conjunto `pld_horario` do catálogo de dados abertos da CCEE, consultado pela API CKAN.
- **Período:** exibe os registros do mês corrente no horário de Brasília; os dados ficam em cache por uma hora.
- **Campos:** data/hora, valor do PLD e subsistema são identificados nos recursos publicados. Se o portal alterar o formato, a tela informa o erro em vez de apresentar dados incompletos.

### Despacho térmico: contrato de dados futuro
Campos recomendados: `data_referencia`, `NUM`, `subsistema`, `modalidade`, `geracao_programada_mwmed`, `geracao_realizada_mwmed`, `disponibilidade_mw`, `cvu_repdoe_r_mwh`, `fonte`, `atualizado_em`.

**Modalidades:** inflexibilidade, ordem de mérito, razão elétrica, garantia energética, unit commitment, recomposição de reserva, exportação e demais modalidades publicadas pelo ONS. Não inferir modalidade apenas pelo CVU.

### Regras de qualidade
1. Não somar potências de configurações acumuladas da aba `UNIDADES_DESSEM`.
2. Não misturar potência instalada (MW), disponibilidade (MW) e geração média (MWmed).
3. Preservar a data de referência e a versão do deck/relatório.
4. Tratar ausências como dados faltantes; CVU zero pode ser valor explícito, não ausência.
5. Vincular usinas pelo código e manter tabela de correspondência para nomes divergentes.

### Referência visual
ONS, Relatório Executivo da Programação Diária da Operação Eletroenergética (REPDOE), 09/12/2026, seções 3 e 7. A página de despacho deverá seguir a segregação por modalidade e subsistema, com maior capacidade de filtragem e histórico.
''')
