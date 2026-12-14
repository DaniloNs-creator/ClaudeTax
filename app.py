"""ClaudeTax: painel da Reforma Tributária do Consumo (IBS / CBS / IS).

Executar com:  streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="ClaudeTax · Reforma Tributária",
    page_icon="🧾",
    layout="wide",
)

paginas = {
    "Visão geral": [
        st.Page("paginas/painel.py", title="Painel", icon="🏠", default=True),
        st.Page("paginas/linha_do_tempo.py", title="Linha do tempo", icon="🕰️"),
    ],
    "Simuladores": [
        st.Page("paginas/importacao.py", title="Importação 2026 × 2027", icon="🚢"),
        st.Page("paginas/preco_venda.py", title="Preço de venda", icon="🏷️"),
        st.Page("paginas/transicao.py", title="Transição 2026–2033", icon="📈"),
    ],
    "Operação": [
        st.Page("paginas/matriz_ncm.py", title="Matriz NCM × cClassTrib", icon="🗂️"),
        st.Page("paginas/calendario.py", title="Calendário de obrigações", icon="📅"),
        st.Page("paginas/plano_acao.py", title="Plano de ação", icon="✅"),
        st.Page("paginas/pendencias.py", title="Pontos a confirmar", icon="❓"),
    ],
}

with st.sidebar:
    st.markdown("### 🧾 ClaudeTax")
    st.caption(
        "Reforma Tributária do Consumo: EC 132/2023, LC 214/2025, LC 227/2026, "
        "Decreto 12.955/2026 e Resolução CGIBS 6/2026. Posição em 13/12/2026."
    )

st.navigation(paginas).run()

st.sidebar.divider()
st.sidebar.caption(
    "Apoio técnico, não substitui parecer jurídico/contábil. "
    "Fontes: Parecer Técnico Häfele e Dossiê Coach Tax (13/12/2026)."
)
