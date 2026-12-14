import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl, pct

st.title("Preço de venda: 2026 × 2027")
st.caption(
    "Quanto cobrar para manter a mesma receita líquida quando PIS/Cofins e IPI saem "
    "e CBS + IBS entram \"por fora\" na nota."
)

with st.sidebar:
    st.subheader("Dados da venda")
    liquida = st.number_input("Receita líquida desejada (R$)", min_value=0.01, value=1_000.0, step=50.0)
    icms = st.number_input(
        "ICMS da operação (%)", 0.0, 40.0, 12.0, 0.5,
        help="Ex.: 12% interestadual Sul/Sudeste, 7% para N/NE/CO/ES, 4% importados (Res. Senado 13/2012), 19,5% interno PR.",
    ) / 100
    ipi = st.number_input("IPI na saída em 2026 (%)", 0.0, 100.0, 5.0, 0.5) / 100
    cbs = st.number_input("CBS 2027 (%)", 0.0, 30.0, c.CBS_PADRAO_2027 * 100, 0.1) / 100
    ibs = st.number_input("IBS 2027 (%)", 0.0, 30.0, c.IBS_2027 * 100, 0.05) / 100
    inclui = st.toggle(
        "Base do ICMS inclui IBS/CBS", value=True,
        help="Confirmado pela SEFA-PR (Boletim 28/2026) a partir de 2027; há controvérsia judicial.",
    )

v26 = c.preco_venda_2026(liquida, icms, ipi)
v27 = c.preco_venda_ibs_cbs(liquida, icms, cbs, ibs, inclui)

m1, m2, m3 = st.columns(3)
m1.metric("Total da nota 2026", brl(v26.total_cliente), help="Produto + IPI")
m2.metric(
    "Total da nota 2027", brl(v27.total_cliente),
    delta=pct(v27.total_cliente / v26.total_cliente - 1), delta_color="inverse",
)
m3.metric(
    "Carga sobre a receita líquida 2027", pct(v27.carga_sobre_liquida),
    delta=f"{(v27.carga_sobre_liquida - v26.carga_sobre_liquida) * 100:+.2f}".replace(".", ",") + " p.p.",
    delta_color="inverse",
)
st.info(
    "Cliente B2B no regime regular credita ICMS e CBS/IBS, então o custo efetivo dele fica perto da "
    "sua receita líquida nos dois anos. Para cliente sem direito a crédito, o custo é o total da nota."
)

df = pd.DataFrame(
    [
        ("Valor do produto (com ICMS)", v26.preco_produto, v27.preco_produto),
        ("ICMS (por dentro)", v26.icms, v27.icms),
        ("PIS/Cofins (por dentro)", v26.pis_cofins, v27.pis_cofins),
        ("IPI (por fora)", v26.ipi, v27.ipi),
        ("CBS (por fora)", v26.cbs, v27.cbs),
        ("IBS (por fora)", v26.ibs, v27.ibs),
        ("Total da nota", v26.total_cliente, v27.total_cliente),
        ("Receita líquida", v26.receita_liquida, v27.receita_liquida),
    ],
    columns=["Item", "2026", "2027"],
)
df["Variação"] = df["2027"] - df["2026"]

col_t, col_g = st.columns([3, 2])
with col_t:
    st.dataframe(
        df.style.format({k: brl for k in ["2026", "2027", "Variação"]}),
        hide_index=True, use_container_width=True,
    )
    st.caption(
        f"Carga sobre a receita líquida: 2026 {pct(v26.carga_sobre_liquida)} · "
        f"2027 {pct(v27.carga_sobre_liquida)}"
    )
with col_g:
    fig = go.Figure()
    for nome, attr in [("Receita líquida", "receita_liquida"), ("ICMS", "icms"),
                       ("PIS/Cofins", "pis_cofins"), ("IPI", "ipi"), ("CBS", "cbs"), ("IBS", "ibs")]:
        fig.add_bar(name=nome, x=["2026", "2027"], y=[getattr(v26, attr), getattr(v27, attr)])
    fig.update_layout(barmode="stack", height=420, margin=dict(t=10, b=10), yaxis_title="R$")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Simulação em lote")
st.caption("Cole ou edite itens abaixo. O preço de 2027 é recalculado para manter a receita líquida de cada linha.")
base = pd.DataFrame(
    {
        "Item": ["Dobradiça 8302.10", "Puxador 8302.42", "Fechadura 8301.40"],
        "Receita líquida": [35.0, 22.0, 180.0],
        "ICMS %": [12.0, 12.0, 4.0],
        "IPI 2026 %": [5.0, 5.0, 9.75],
    }
)
lote = st.data_editor(base, num_rows="dynamic", use_container_width=True, key="lote_preco")
res = []
for _, r in lote.dropna(subset=["Receita líquida"]).iterrows():
    a = c.preco_venda_2026(r["Receita líquida"], r["ICMS %"] / 100, r["IPI 2026 %"] / 100)
    b = c.preco_venda_ibs_cbs(r["Receita líquida"], r["ICMS %"] / 100, cbs, ibs, inclui)
    res.append((r["Item"], a.total_cliente, b.total_cliente, b.total_cliente / a.total_cliente - 1))
if res:
    out = pd.DataFrame(res, columns=["Item", "Nota 2026", "Nota 2027", "Variação %"])
    st.dataframe(
        out.style.format({"Nota 2026": brl, "Nota 2027": brl, "Variação %": lambda v: pct(v)}),
        hide_index=True, use_container_width=True,
    )
    st.download_button("Baixar CSV", out.to_csv(index=False, sep=";", decimal=","), "simulacao_precos.csv")

with st.expander("Premissas e limites do cálculo"):
    st.markdown(
        """
- **2026:** ICMS por dentro; PIS/Cofins 9,25% por dentro com exclusão do ICMS da base (Tema 69); IPI por fora. CBS 0,9% e IBS 0,1% de teste são compensados e não entram no preço.
- **2027:** IBS/CBS por fora, com base = valor do produto menos ICMS (LC 214, art. 12, §2º). IPI zerado (exceto ZFM).
- Não considera ICMS-ST, DIFAL, FCP, descontos, frete nem benefícios do Paraná Competitivo.
- A trajetória a partir de 2029 está no simulador de transição.
"""
    )
