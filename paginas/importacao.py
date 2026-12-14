import pandas as pd
import plotly.express as px
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl, brl_delta, pct

st.title("Importação: 2026 × 2027")
st.caption(
    "Tributos pagos no desembaraço e custo de financiar o crédito até a revenda. "
    "Em 2026 há PIS/Cofins-Importação; a partir de 01/01/2027, CBS + IBS (art. 76 LC 214)."
)

with st.sidebar:
    st.subheader("Dados da importação")
    va = st.number_input("Valor aduaneiro (R$)", min_value=0.0, value=100_000.0, step=1_000.0)
    ii = st.number_input("Alíquota do II (%)", 0.0, 100.0, 16.0, 0.5) / 100
    ipi_2026 = st.number_input("IPI em 2026 (%)", 0.0, 100.0, 5.0, 0.5) / 100
    ipi_2027 = st.number_input(
        "IPI em 2027 (%)", 0.0, 100.0, 0.0, 0.5,
        help="Zerado em 2027, exceto produtos com industrialização incentivada na ZFM.",
    ) / 100
    outros = st.number_input(
        "Outros na base (R$)", min_value=0.0, value=1_500.0, step=100.0,
        help="Siscomex, AFRMM, CIDE, antidumping.",
    )
    icms = st.number_input("ICMS-Importação (%)", 0.0, 40.0, 18.0, 0.5) / 100
    inclui = st.toggle(
        "Base do ICMS inclui IBS/CBS (2027–2032)", value=True,
        help="Confirmado pela SEFA-PR (Boletim 28/2026) a partir de 2027; há controvérsia judicial.",
    )
    st.subheader("Caixa")
    taxa = st.number_input("Custo do dinheiro (% a.m.)", 0.0, 10.0, 1.2, 0.1) / 100
    dias = st.number_input(
        "Dias entre desembaraço e uso do crédito", 0, 365, 60, 5,
        help="Prazo médio de estoque + giro até o crédito compensar o débito da revenda.",
    )
    oea = st.toggle(
        "Importador OEA (diferimento)", value=False,
        help="OEA pode diferir o pagamento de IBS/CBS (Decreto 12.955/2026 e Res. CGIBS 6/2026).",
    )

r26 = c.simular_importacao(va, ii, ipi_2026, outros, icms, ano=2026,
                           taxa_mensal=taxa, dias_ate_credito=dias)
r27 = c.simular_importacao(va, ii, ipi_2027, outros, icms, ano=2027,
                           icms_base_inclui_ibs_cbs=inclui,
                           taxa_mensal=taxa, dias_ate_credito=dias)
if oea:
    # Sem pré-pagamento de IBS/CBS: o custo financeiro fica só sobre o ICMS/IPI.
    r27.custo_financeiro = (r27.tributos_creditaveis - r27.cbs - r27.ibs) * taxa * (dias / 30)

m1, m2, m3 = st.columns(3)
m1.metric("Desembolso no desembaraço 2026", brl(r26.total_tributos))
m2.metric(
    "Desembolso no desembaraço 2027", brl(r27.total_tributos),
    delta=brl_delta(r27.total_tributos - r26.total_tributos), delta_color="inverse",
)
m3.metric(
    "Custo financeiro do crédito 2027", brl(r27.custo_financeiro),
    delta=brl_delta(r27.custo_financeiro - r26.custo_financeiro), delta_color="inverse",
)

linhas = [
    ("II", r26.ii, r27.ii),
    ("IPI", r26.ipi, r27.ipi),
    ("PIS-Importação", r26.pis, r27.pis),
    ("Cofins-Importação", r26.cofins, r27.cofins),
    (f"CBS ({pct(c.CBS_PADRAO_2027, 1)})", r26.cbs, r27.cbs),
    (f"IBS ({pct(c.IBS_2027, 1)})", r26.ibs, r27.ibs),
    ("ICMS", r26.icms, r27.icms),
]
df = pd.DataFrame(linhas, columns=["Tributo", "2026", "2027"])
df["Variação"] = df["2027"] - df["2026"]

col_t, col_g = st.columns([3, 2])
with col_t:
    st.subheader("Composição")
    tabela = pd.concat([
        df,
        pd.DataFrame([
            ("Total de tributos", r26.total_tributos, r27.total_tributos, r27.total_tributos - r26.total_tributos),
            ("Creditáveis (Lucro Real)", r26.tributos_creditaveis, r27.tributos_creditaveis,
             r27.tributos_creditaveis - r26.tributos_creditaveis),
            ("Base IBS/CBS", 0.0, r27.base_ibs_cbs, r27.base_ibs_cbs),
            ("Base ICMS", r26.base_icms, r27.base_icms, r27.base_icms - r26.base_icms),
        ], columns=df.columns),
    ])
    st.dataframe(
        tabela.style.format({k: brl for k in ["2026", "2027", "Variação"]}),
        hide_index=True, use_container_width=True, height=(len(tabela) + 1) * 35 + 3,
    )
with col_g:
    st.subheader("Gráfico")
    longo = df.melt(id_vars="Tributo", value_vars=["2026", "2027"], var_name="Ano", value_name="Valor")
    longo = longo[longo["Valor"] > 0]
    fig = px.bar(longo, x="Ano", y="Valor", color="Tributo", text_auto=".2s")
    fig.update_layout(height=420, margin=dict(t=10, b=10), yaxis_title="R$")
    st.plotly_chart(fig, use_container_width=True)

with st.expander("Premissas e limites do cálculo"):
    st.markdown(
        """
- **2026:** PIS-Importação 2,1% e Cofins-Importação 9,65% sobre o valor aduaneiro; CBS/IBS de teste sem recolhimento.
- **2027:** base do IBS/CBS = valor aduaneiro + II + IPI + outros (Siscomex, AFRMM, CIDE, antidumping); IBS/CBS "por fora".
- **ICMS:** "por dentro"; a inclusão de IBS/CBS na base é uma opção, porque a leitura ainda precisa ser confirmada.
- **Crédito:** no Lucro Real, IBS/CBS pagos no desembaraço viram crédito só depois de recolhidos; o custo financeiro usa juros simples sobre os tributos creditáveis.
- **OEA:** quando marcado, IBS/CBS deixam de ser pré-pagos e saem do custo financeiro.
- Não considera Paraná Competitivo, drawback, ex-tarifário, Imposto Seletivo (não alcança ferragens) nem cotação cambial.
"""
    )
