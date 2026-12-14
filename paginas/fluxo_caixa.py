import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl

st.title("Fluxo de caixa de IBS/CBS em 2027")
st.caption(
    "Mostra o efeito de pagar IBS/CBS no desembaraço e só compensar na apuração, com e sem split payment. "
    "Em 2027 o split é opcional e B2B; a obrigatoriedade provável é 2028, ainda sem ato formal."
)

with st.sidebar:
    st.subheader("Operação mensal")
    imp = st.number_input("Importações por mês (base IBS/CBS, R$)", 0.0, value=2_000_000.0, step=100_000.0)
    vendas = st.number_input("Vendas por mês (base IBS/CBS, R$)", 0.0, value=3_000_000.0, step=100_000.0)
    outros = st.number_input("Outros créditos por mês (serviços, fretes, R$)", 0.0, value=20_000.0, step=5_000.0)
    aliq = (st.number_input("CBS + IBS (%)", 0.0, 40.0, (c.CBS_PADRAO_2027 + c.IBS_2027) * 100, 0.1) / 100)
    taxa = st.number_input("Custo do dinheiro (% a.m.)", 0.0, 10.0, 1.2, 0.1) / 100
    st.caption("Na apuração, o crédito de IBS/CBS pago na importação abate o débito das vendas.")

sem = pd.DataFrame(c.fluxo_caixa_2027(imp, vendas, aliq, outros, split_payment=False))
com = pd.DataFrame(c.fluxo_caixa_2027(imp, vendas, aliq, outros, split_payment=True))

k1, k2, k3 = st.columns(3)
k1.metric("IBS/CBS pagos no desembaraço por mês", brl(imp * aliq))
k2.metric("Débito das vendas por mês", brl(vendas * aliq))
k3.metric("Saldo credor no fim de 2027", brl(sem["saldo_credor"].iloc[-1]),
          help="Quando as importações superam as vendas, o crédito acumula.")

fig = go.Figure()
fig.add_bar(name="Pago na importação", x=sem["mes"], y=sem["pago_importacao"])
fig.add_bar(name="Recolhido na apuração (sem split)", x=sem["mes"], y=sem["saida_caixa"] - sem["pago_importacao"])
fig.add_scatter(name="Saída total com split", x=com["mes"], y=com["saida_caixa"], mode="lines+markers")
fig.update_layout(barmode="stack", height=380, margin=dict(t=10, b=10), yaxis_title="R$")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Apuração mês a mês (sem split payment)")
st.dataframe(
    sem.rename(columns={"mes": "Mês", "pago_importacao": "Pago na importação", "debito_vendas": "Débito vendas",
                        "creditos": "Créditos disponíveis", "apurado": "A recolher", "saldo_credor": "Saldo credor",
                        "saida_caixa": "Saída de caixa"})
    .style.format({k: brl for k in ["Pago na importação", "Débito vendas", "Créditos disponíveis", "A recolher",
                                    "Saldo credor", "Saída de caixa"]}),
    hide_index=True, use_container_width=True,
)

ganho_sem = sem["saida_caixa"].sum()
ganho_com = com["saida_caixa"].sum()
st.subheader("Efeito do split payment")
st.markdown(
    f"Sem split, o débito de cada mês sai no mês seguinte: em 2027 a saída soma **{brl(ganho_sem)}**. "
    f"Com split, o imposto é retido no recebimento, no mesmo mês: **{brl(ganho_com)}**. "
    f"A diferença de prazo equivale a cerca de **{brl(vendas * aliq * taxa)}** por mês de custo financeiro "
    f"(débito mensal × taxa)."
)

with st.expander("Premissas e limites"):
    st.markdown(
        """
- Apuração mensal não cumulativa; crédito da importação disponível na apuração do mesmo mês (depende do pagamento).
- Sem split: recolhimento no mês seguinte ao fato gerador. A data exata de vencimento de 2027 ainda precisa de fonte oficial (o parecer cita a Res. CGIBS 14/2026, que trata de outro tema).
- Com split: o imposto destacado é retido na liquidação financeira, no mês da venda (simplificação: venda à vista).
- Não considera prazo de recebimento, crédito presumido de estoque, PUC de PIS/Cofins nem ressarcimento do saldo credor.
"""
    )
