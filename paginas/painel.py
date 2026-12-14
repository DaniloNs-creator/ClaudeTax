from datetime import date

import pandas as pd
import streamlit as st

from claudetax import calculos as c
from claudetax import dados
from claudetax.ui import data_br, hoje, pct

st.title("Reforma Tributária do Consumo")
st.caption(f"Posição dos documentos-base: {data_br(dados.POSICAO)} · Hoje: {data_br(hoje())}")

dias = (dados.GO_LIVE_CBS - hoje()).days
col1, col2, col3, col4 = st.columns(4)
col1.metric("CBS padrão 2027", pct(c.CBS_PADRAO_2027, 1), help="Referência 10,5% menos 0,1 p.p. (Res. Senado 61/2026)")
col2.metric("IBS 2027", pct(c.IBS_2027, 2), help="0,05% UF + 0,05% município")
col3.metric("PIS/Cofins hoje", pct(c.PIS_COFINS_NC, 2), help="Extintos em 01/01/2027")
col4.metric(
    "Go-live da CBS",
    data_br(dados.GO_LIVE_CBS),
    f"{dias} dias" if dias >= 0 else "em vigor",
    delta_color="off",
)

st.subheader("O que mais importa agora")
for item in dados.DESTAQUES:
    st.markdown(f"- {item}")

st.subheader("Correções sobre o parecer à diretoria")
st.caption("Pontos em que o parecer de 13/12/2026 diverge do dossiê ou da verificação de 14/12/2026. O app já usa a versão correta.")
st.dataframe(pd.DataFrame(dados.CORRECOES, columns=["Tema", "Parecer dizia", "Correto"]), hide_index=True,
             use_container_width=True)

st.subheader("Próximas obrigações")
cal = pd.DataFrame(dados.CALENDARIO, columns=["Data", "Obrigação", "Situação", "Observação"])
cal["Data"] = pd.to_datetime(cal["Data"]).dt.date
proximas = cal[(cal["Data"] >= hoje()) & (cal["Situação"] != "Não se aplica")].sort_values("Data").head(8).copy()
proximas["Faltam (dias)"] = proximas["Data"].apply(lambda d: (d - hoje()).days)
st.dataframe(
    proximas[["Data", "Faltam (dias)", "Obrigação", "Situação", "Observação"]],
    hide_index=True,
    use_container_width=True,
    column_config={"Data": st.column_config.DateColumn(format="DD/MM/YYYY")},
)
st.page_link("paginas/calendario.py", label="Ver calendário completo", icon="📅")

st.subheader("Risco jurídico: ADI 8053")
st.warning(
    "Ajuizada em 25/11/2026 por CNA, CNC e CNT (relator min. Dias Toffoli), pede adiar a cobrança "
    "integral da CBS marcada para 01/01/2027 e, subsidiariamente, que 2027 seja ano de conformidade "
    "sem multas. Sem liminar até 13/12/2026. A Receita estima R$ 65,46 bi de perda com um ano de "
    "adiamento. **Cenário-base: go-live em 01/01/2027, com plano de contingência.**"
)

with st.expander("Premissas da empresa"):
    st.table(pd.DataFrame(dados.EMPRESA.items(), columns=["Item", "Premissa"]).set_index("Item"))
