import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from claudetax import calculos as c
from claudetax import dados
from claudetax.ui import brl, pct

st.title("Cursos e treinamentos (NFS-e)")
st.caption(
    "Cursos livres e treinamentos corporativos não estão na lista fechada de educação com redução de 60% "
    "(LC 214 arts. 128–129 e Anexo II) e pagam a alíquota padrão a partir de 2027. A redução vale só para educação "
    "formal (infantil, fundamental, médio, técnico, superior, extensão de IES credenciada, educação especial)."
)

with st.sidebar:
    st.subheader("Curso")
    liquida = st.number_input("Receita líquida por turma (R$)", 0.01, value=20_000.0, step=1_000.0)
    iss = st.number_input("ISS do município (%)", 2.0, 5.0, 5.0, 0.5) / 100
    reducao = st.toggle("Enquadra na redução de 60% (educação formal/extensão de IES)", False)
    st.subheader("Insumos com crédito em 2027")
    insumos = st.number_input("Instrutores PJ, plataformas, locação (R$ por turma)", 0.0, value=6_000.0, step=500.0)
    st.caption("Crédito depende do pagamento do fornecedor; regra transitória admite crédito pela nota enquanto não há split.")

aliq = (c.CBS_PADRAO_2027 + c.IBS_2027) * (0.4 if reducao else 1.0)
# 2026: ISS por dentro + PIS/Cofins 9,25% por dentro (Lucro Real)
p26 = liquida / (1 - iss - c.PIS_COFINS_NC)
# 2027: ISS por dentro; IBS/CBS por fora sobre o valor sem ISS (simplificação)
p27 = liquida / (1 - iss)
ibscbs27 = (p27 - p27 * iss) * aliq
nota27 = p27 + ibscbs27
cred_insumos26 = insumos * c.PIS_COFINS_NC
cred_insumos27 = insumos * (c.CBS_PADRAO_2027 + c.IBS_2027)

k1, k2, k3 = st.columns(3)
k1.metric("Nota 2026", brl(p26))
k2.metric("Nota 2027", brl(nota27), delta=pct(nota27 / p26 - 1), delta_color="inverse")
k3.metric("Alíquota IBS/CBS aplicada", pct(aliq))

df = pd.DataFrame([
    ("Valor do serviço (com ISS)", p26, p27),
    ("ISS", p26 * iss, p27 * iss),
    ("PIS/Cofins", p26 * c.PIS_COFINS_NC, 0.0),
    ("CBS + IBS (por fora)", 0.0, ibscbs27),
    ("Total da nota", p26, nota27),
    ("Crédito sobre insumos (Häfele)", cred_insumos26, cred_insumos27),
    ("Custo para cliente B2B com crédito (Lucro Real)", p26 * (1 - c.PIS_COFINS_NC), nota27 - ibscbs27),
    ("Custo para cliente sem crédito (B2C, PF)", p26, nota27),
], columns=["Item", "2026", "2027"])
st.dataframe(df.style.format({"2026": brl, "2027": brl}), hide_index=True, use_container_width=True)

st.subheader("Trajetória até 2033")
linhas = c.aliquotas_transicao()
anos = [l["ano"] for l in linhas]
fig = go.Figure()
fig.add_bar(name="ISS", x=anos, y=[iss * l["fator_icms_iss"] * 100 for l in linhas])
fig.add_bar(name="PIS/Cofins", x=anos, y=[c.PIS_COFINS_NC * 100 if a == 2026 else 0 for a in anos])
fig.add_bar(name="CBS", x=anos, y=[(l["cbs"] * (0.4 if reducao and l["ano"] > 2026 else 1)) * 100 for l in linhas])
fig.add_bar(name="IBS", x=anos, y=[(l["ibs"] * (0.4 if reducao and l["ano"] > 2026 else 1)) * 100 for l in linhas])
fig.update_layout(barmode="stack", height=340, margin=dict(t=10, b=10), yaxis_title="% nominal", xaxis=dict(dtick=1))
st.plotly_chart(fig, use_container_width=True)
st.caption("IBS de referência pleno de 18,7% (premissa); ISS cai a 90%, 80%, 70%, 60% de 2029 a 2032 e se extingue em 2033.")

st.subheader("Datas da NFS-e")
st.dataframe(pd.DataFrame(dados.NFSE_CURSOS, columns=["Data", "Grupo", "Situação"]), hide_index=True,
             use_container_width=True)
st.warning(
    "Leitura conservadora: emitir a NFS-e dos cursos **já com o grupo IBS/CBS** antes de 01/01/2027. Confira em qual "
    "subitem da lista de serviços os cursos se enquadram e se o município aderiu ao padrão nacional.",
    icon="⚠️",
)

st.subheader("Mitigação")
for i, t in enumerate([
    "Cláusula de repasse de tributos nos contratos de treinamento.",
    "Segregar receitas por NBS (cursos livres × eventual extensão com IES credenciada).",
    "Avaliar parceria com IES credenciada para programas que possam ter a redução de 60%.",
    "Exigir nota com IBS/CBS dos instrutores PJ e plataformas para garantir o crédito.",
    "Comunicar clientes B2B: o IBS/CBS destacado é crédito para eles, o que neutraliza o aumento nominal.",
], 1):
    st.checkbox(f"{i}. {t}", key=f"cursos_{i}")
