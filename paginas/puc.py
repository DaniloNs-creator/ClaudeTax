import pandas as pd
import plotly.express as px
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl

st.title("Saldo credor de PIS/Cofins → PUC")
st.caption(
    "IN RFB 2.355/2026 criou o Pedido de Utilização de Crédito (PUC) no PER/DCOMP Web para usar o saldo de "
    "PIS/Cofins não cumulativos existente em 31/12/2026 (LC 214 arts. 378 ss.)."
)

with st.expander("Regras do PUC", expanded=True):
    st.markdown(
        """
- **Um pedido por trimestre e por tributo** (PIS e Cofins separados).
- Só **depois da transmissão da EFD-Contribuições de dez/2026**.
- Saldo puxado automaticamente dos **registros 1100 (PIS) e 1500 (Cofins)**, sem edição: fechar a escrituração com cuidado.
- Uso em até **5 anos contados do fim do trimestre** de origem.
- Créditos em litígio ficam fora; PER transmitidos após dez/2026 são deduzidos; há análise de risco antes da aprovação.
- Destinos: compensar com CBS, compensar com outros tributos federais ou ressarcir, nos casos já permitidos. Créditos parcelados só contra a CBS.
"""
    )

st.subheader("1. Saldos por trimestre (registros 1100/1500)")
if "puc" not in st.session_state:
    linhas = []
    for ano in (2025, 2026):
        for t in ("T1", "T2", "T3", "T4"):
            linhas.append([f"{ano}{t}", "PIS", 0.0])
            linhas.append([f"{ano}{t}", "Cofins", 0.0])
    linhas[-2][2], linhas[-1][2] = 35_000.0, 160_000.0
    linhas[-4][2], linhas[-3][2] = 20_000.0, 92_000.0
    st.session_state.puc = pd.DataFrame(linhas, columns=["Trimestre", "Tributo", "Saldo"])

saldos = st.data_editor(
    st.session_state.puc, num_rows="dynamic", use_container_width=True, key="ed_puc",
    column_config={"Tributo": st.column_config.SelectboxColumn(options=["PIS", "Cofins"]),
                   "Trimestre": st.column_config.TextColumn(help="Formato AAAAT1..T4")},
)
saldos = saldos[saldos["Saldo"].fillna(0) > 0]

debito = st.number_input("Débito mensal de CBS disponível para compensar (R$)", 0.0, value=60_000.0, step=5_000.0)
r = c.plano_puc(
    [{"trimestre": s["Trimestre"], "tributo": s["Tributo"], "saldo": s["Saldo"]} for _, s in saldos.iterrows()],
    debito,
)

st.subheader("2. Pedidos a transmitir")
ped = pd.DataFrame(r["pedidos"])
if ped.empty:
    st.info("Informe ao menos um saldo.")
    st.stop()
ped = ped.rename(columns={"trimestre": "Trimestre", "tributo": "Tributo", "saldo": "Saldo", "prazo": "Usar até"})
ped.insert(0, "Pedido", range(1, len(ped) + 1))
st.dataframe(ped.style.format({"Saldo": brl}), hide_index=True, use_container_width=True)

st.subheader("3. Consumo contra a CBS")
cons = pd.DataFrame(r["consumo"])
k1, k2, k3 = st.columns(3)
k1.metric("Saldo total", brl(ped["Saldo"].sum()))
k2.metric("Meses para consumir", len(cons))
k3.metric("Saldo que venceria sem uso", brl(r["perdido"]), help="Considerando só compensação com CBS.")
if not cons.empty:
    fig = px.area(cons, x="competencia", y="saldo", height=300, labels={"competencia": "Competência", "saldo": "Saldo restante (R$)"})
    fig.update_layout(margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
st.caption(
    "Simulação: consome primeiro os trimestres mais antigos, começando em 02/2027. Para saldos grandes, avalie "
    "também compensar com outros tributos federais ou ressarcimento."
)

st.subheader("Checklist")
for i, t in enumerate([
    "Conferir saldos dos registros 1100/1500 nas EFD-Contribuições dos últimos 5 anos.",
    "Retirar créditos em litígio e PER pendentes.",
    "Transmitir a EFD-Contribuições de dez/2026 (prazo normal em fev/2027).",
    "Transmitir um PUC por trimestre e por tributo, do mais antigo ao mais novo.",
    "Controlar o prazo de 5 anos de cada trimestre.",
], 1):
    st.checkbox(f"{i}. {t}", key=f"puc_chk_{i}")
