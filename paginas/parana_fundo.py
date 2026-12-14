import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from claudetax import dados
from claudetax.ui import brl

st.title("Paraná Competitivo × Fundo de Compensação")
st.caption(
    "Decreto PR 7.721/2024; EC 132/2023 art. 12 §4º; LC 214/2025 arts. 384–385; LC 160/2017 art. 3º §2º-A; "
    "Portaria RFB 635/2025."
)

st.error(
    "**Risco de exclusão real.** EC 132 art. 12 §4º e LC 214 art. 384 excluem do Fundo os benefícios concedidos "
    "nos termos do art. 3º §2º-A da LC 160/2017: atividade comercial (atacado/distribuição) e atividade portuária "
    "ou aeroportuária ligada ao comércio internacional. Sendo importadora e revendedora, o benefício da Häfele pode "
    "cair nessa exclusão. **Não protocolar nem orçar a compensação antes de parecer jurídico sobre o ato concessivo.**",
    icon="🚩",
)

st.subheader("1. Teste de enquadramento")
q = {}
q["comercial"] = st.radio("O benefício foi concedido para atividade comercial / importação (LC 160 art. 3º §2º-A)?",
                          ["Sim", "Não", "Não sei"], index=2, horizontal=True)
q["oneroso"] = st.radio("É oneroso: concedido com prazo certo e contrapartidas concretas (LC 214 art. 385)?",
                        ["Sim", "Não", "Não sei"], index=2, horizontal=True)
q["ato"] = st.radio("O ato concessivo é anterior a 31/05/2023?", ["Sim", "Não", "Não sei"], index=2, horizontal=True)
q["aptidao"] = st.radio("Há declaração de aptidão do programa pela RFB?", ["Sim", "Não", "Não sei"], index=1,
                        horizontal=True)

if q["comercial"] == "Sim" or q["oneroso"] == "Não" or q["ato"] == "Não":
    st.error("Resultado: **provavelmente excluído do Fundo.** Não considerar a compensação no orçamento 2029+.")
elif "Não sei" in (q["comercial"], q["oneroso"], q["ato"]):
    st.warning("Resultado: **indefinido.** Reunir ato concessivo e termo de adesão e pedir parecer jurídico.")
else:
    st.success("Resultado: **potencialmente elegível.** Seguir o checklist de requisitos abaixo.")
if q["aptidao"] != "Sim":
    st.info("Sem declaração de aptidão a análise leva 240 dias (contra 120) e a aprovação tácita só produz efeitos em 02/01/2029.")

st.subheader("2. Requisitos (Portaria RFB 635/2025)")
for i, r in enumerate(dados.REQUISITOS_FUNDO, 1):
    st.checkbox(r, key=f"fundo_{i}")

st.subheader("3. Redução do benefício na transição")
st.caption("Benefícios de ICMS caem na mesma proporção do ICMS: 100% até 2028, 90% a 60% de 2029 a 2032, zero em 2033.")
beneficio = st.number_input("Benefício anual de ICMS hoje (R$)", 0.0, value=5_000_000.0, step=100_000.0)
res_sefa = st.toggle("Aplicar a leitura de 50% em 2028 (Res. SEFA 469/2026, não verificada)", False)
fatores = {2026: 1.0, 2027: 1.0, 2028: 0.5 if res_sefa else 1.0, 2029: 0.9, 2030: 0.8, 2031: 0.7, 2032: 0.6, 2033: 0.0}
df = pd.DataFrame([(a, beneficio * f, beneficio - beneficio * f) for a, f in fatores.items()],
                  columns=["Ano", "Benefício mantido", "Perda (compensável só se elegível)"])
fig = go.Figure()
fig.add_bar(name="Benefício mantido", x=df["Ano"], y=df["Benefício mantido"])
fig.add_bar(name="Perda", x=df["Ano"], y=df["Perda (compensável só se elegível)"])
fig.update_layout(barmode="stack", height=320, margin=dict(t=10, b=10), xaxis=dict(dtick=1), yaxis_title="R$")
st.plotly_chart(fig, use_container_width=True)
st.dataframe(df.style.format({"Benefício mantido": brl, "Perda (compensável só se elegível)": brl}),
             hide_index=True, use_container_width=True)
st.caption("Fundo da União: R$ 160 bi para benefícios onerosos de 01/01/2029 a 31/12/2032. Requerimento até 31/12/2028.")

st.subheader("4. Próximos passos")
for i, t in enumerate([
    "Reunir ato concessivo, termo de adesão e apurações dos últimos anos.",
    "Pedir parecer jurídico sobre a exclusão do art. 3º §2º-A da LC 160/2017.",
    "Consultar a SEFA-PR sobre a declaração de aptidão do programa.",
    "Verificar Res. SEFA 227/228/229/2026, 469/2026 e NPF Conjunta REPR/CAET 002/2026.",
    "Aderir ao DTE com antecedência, se for requerer.",
], 1):
    st.checkbox(f"{i}. {t}", key=f"pr_passos_{i}")
