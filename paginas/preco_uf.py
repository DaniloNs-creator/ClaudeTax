import pandas as pd
import plotly.express as px
import streamlit as st

from claudetax import calculos as c
from claudetax import dados
from claudetax.ui import brl, pct

st.title("Preço por UF de destino (2027)")
st.caption(
    "Saída de Pinhais/PR com mercadoria importada: ICMS interestadual de 4% (Res. Senado 13/2012), DIFAL quando o "
    "destinatário não é contribuinte, IBS/CBS por fora com IBS para a UF e o município de destino. "
    "Preço calculado para manter a mesma receita líquida em todas as UFs."
)

with st.sidebar:
    st.subheader("Premissas")
    liquida = st.number_input("Receita líquida desejada (R$)", 0.01, value=1_000.0, step=50.0)
    interestadual = st.selectbox(
        "Alíquota interestadual", [4.0, 7.0, 12.0], index=0,
        help="4% para importados sem industrialização ou com conteúdo de importação acima de 40%.",
    ) / 100
    contribuinte = st.toggle("Destinatário contribuinte de ICMS", True,
                             help="Se não contribuinte, o remetente recolhe o DIFAL.")
    inclui = st.toggle("IBS/CBS na base do ICMS", True, help="Boletim SEFA-PR 28/2026.")
    cbs = st.number_input("CBS (%)", 0.0, 30.0, c.CBS_PADRAO_2027 * 100, 0.1) / 100
    ibs = st.number_input("IBS (%)", 0.0, 30.0, c.IBS_2027 * 100, 0.05) / 100
    ipi26 = st.number_input("IPI na saída em 2026 (%)", 0.0, 50.0, 5.0, 0.5) / 100

st.subheader("Alíquotas internas por UF")
st.caption("Alíquota modal 2026 e FCP. Fonte: brasilindicadores.com.br/icms (14/12/2026). Edite se o produto tiver alíquota diferente da modal.")
uf_df = pd.DataFrame(
    [(uf, dados.REGIAO_UF[uf], a, f) for uf, (a, f) in dados.ICMS_UF.items()],
    columns=["UF", "Região", "ICMS interno %", "FCP %"],
)
uf_df = st.data_editor(uf_df, hide_index=True, use_container_width=True, disabled=["UF", "Região"], key="ed_uf",
                       height=300)

linhas = []
for _, r in uf_df.iterrows():
    interna = r["UF"] == "PR"
    aliq_int = r["ICMS interno %"] / 100
    v27 = c.preco_por_uf(liquida, interestadual, aliq_int, r["FCP %"] / 100, contribuinte, cbs, ibs, inclui, interna)
    icms26 = aliq_int if interna else interestadual
    difal26 = 0.0 if (interna or contribuinte) else max(aliq_int + r["FCP %"] / 100 - interestadual, 0)
    v26 = c.preco_venda_2026(liquida, icms26 + difal26, ipi26)
    linhas.append({
        "UF": r["UF"], "Região": r["Região"], "Operação": "Interna" if interna else "Interestadual",
        "Nota 2026": v26.total_cliente, "Produto 2027": v27["preco_produto"], "ICMS origem": v27["icms_origem"],
        "DIFAL": v27["difal"], "CBS": v27["cbs"], "IBS (destino)": v27["ibs"], "Nota 2027": v27["total_nota"],
        "Variação": v27["total_nota"] / v26.total_cliente - 1, "Carga 2027": v27["carga"],
    })
res = pd.DataFrame(linhas).sort_values("Nota 2027")

k1, k2, k3 = st.columns(3)
k1.metric("Menor nota 2027", f"{res.iloc[0]['UF']} · {brl(res.iloc[0]['Nota 2027'])}")
k2.metric("Maior nota 2027", f"{res.iloc[-1]['UF']} · {brl(res.iloc[-1]['Nota 2027'])}")
k3.metric("Variação média 2026 → 2027", pct(res["Variação"].mean()))

fig = px.bar(res, x="UF", y="Nota 2027", color="Região", height=360,
             hover_data={"Nota 2026": ":.2f", "DIFAL": ":.2f", "Variação": ":.2%"})
fig.update_layout(margin=dict(t=10, b=10), yaxis_title="Total da nota (R$)")
st.plotly_chart(fig, use_container_width=True)

moeda = ["Nota 2026", "Produto 2027", "ICMS origem", "DIFAL", "CBS", "IBS (destino)", "Nota 2027"]
st.dataframe(
    res.style.format({k: brl for k in moeda} | {"Variação": pct, "Carga 2027": pct}),
    hide_index=True, use_container_width=True, height=600,
)
st.download_button("Baixar tabela (CSV)", res.to_csv(index=False, sep=";", decimal=","), "preco_por_uf_2027.csv")

with st.expander("Premissas e limites"):
    st.markdown(
        """
- **ICMS-ST não modelado.** ST e DIFAL continuam sobre a parcela do ICMS até 2032 e só se extinguem em 2033. Confira por UF e CEST (em SP, a Portaria SRE 34/2026 tirou ferramentas 8201–8208 da ST desde 01/10/2026).
- **DIFAL a não contribuinte:** base única por dentro (simplificação). Várias UFs usam base dupla; o resultado pode subestimar o DIFAL.
- **IBS** não tem DIFAL e, em regra, não tem ST: segue o destino (UF e município do adquirente).
- **2026:** PIS/Cofins 9,25% por dentro (Tema 69) e IPI por fora; CBS/IBS de teste não entram no preço.
- Benefícios do Paraná Competitivo (crédito presumido/diferimento) não estão no cálculo.
"""
    )
