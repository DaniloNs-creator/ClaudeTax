import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl, pct

st.title("Transição 2026–2033")
st.caption("CBS e IBS sobem enquanto ICMS e ISS caem (ADCT art. 128). Valores após 2028 são estimativas.")

with st.sidebar:
    st.subheader("Premissas")
    cbs_ref = st.number_input(
        "CBS de referência (%)", 0.0, 30.0, c.CBS_REFERENCIA_2027 * 100, 0.1,
        help="Res. Senado 61/2026 fixou 10,5% para 2027.",
    ) / 100
    ibs_ref = st.number_input(
        "IBS de referência pleno (%)", 0.0, 40.0, 18.7, 0.1,
        help="Premissa citada no dossiê (Res. CGIBS 14/2026). A alíquota definitiva ainda não foi fixada.",
    ) / 100
    icms = st.number_input("ICMS atual da operação (%)", 0.0, 40.0, 19.5, 0.5) / 100
    iss = st.number_input("ISS atual dos cursos (%)", 0.0, 5.0, 5.0, 0.5) / 100
    valor = st.number_input("Valor da operação para simular (R$)", 0.0, value=10_000.0, step=500.0)

linhas = c.aliquotas_transicao(cbs_ref, ibs_ref)
df = pd.DataFrame(linhas)
df["icms"] = icms * df["fator_icms_iss"]
df["iss"] = iss * df["fator_icms_iss"]
df["pis_cofins"] = [c.PIS_COFINS_NC if a == 2026 else 0.0 for a in df["ano"]]

tab1, tab2 = st.tabs(["Mercadorias", "Cursos e treinamentos"])

def grafico(colunas: dict[str, str]) -> go.Figure:
    fig = go.Figure()
    for col, nome in colunas.items():
        fig.add_bar(name=nome, x=df["ano"], y=df[col] * 100)
    fig.update_layout(barmode="stack", height=380, margin=dict(t=10, b=10),
                      yaxis_title="% (nominal, sem cálculo por dentro)", xaxis=dict(dtick=1))
    return fig

with tab1:
    st.plotly_chart(grafico({"pis_cofins": "PIS/Cofins", "cbs": "CBS", "ibs": "IBS", "icms": "ICMS"}),
                    use_container_width=True)
    t = df[["ano", "pis_cofins", "cbs", "ibs", "icms", "observacao"]].copy()
    t["total nominal"] = t["pis_cofins"] + t["cbs"] + t["ibs"] + t["icms"]
    t["tributos sobre R$"] = t["total nominal"] * valor
    st.dataframe(
        t.rename(columns={"ano": "Ano", "pis_cofins": "PIS/Cofins", "cbs": "CBS", "ibs": "IBS",
                          "icms": "ICMS", "observacao": "Observação", "total nominal": "Total nominal",
                          "tributos sobre R$": f"Tributos sobre {brl(valor)}"})
        .style.format({k: pct for k in ["PIS/Cofins", "CBS", "IBS", "ICMS", "Total nominal"]}
                      | {f"Tributos sobre {brl(valor)}": brl}),
        hide_index=True, use_container_width=True,
    )
    st.caption("Em 2026 a CBS (0,9%) e o IBS (0,1%) são só destacados e compensados com PIS/Cofins.")

with tab2:
    st.markdown(
        "Cursos livres e treinamentos corporativos **não** constam da lista de educação com redução "
        "de 60% (arts. 128–129 e Anexo II da LC 214) e pagam a alíquota padrão a partir de 2027."
    )
    st.plotly_chart(grafico({"pis_cofins": "PIS/Cofins", "cbs": "CBS", "ibs": "IBS", "iss": "ISS"}),
                    use_container_width=True)
    reducao = st.toggle("Simular com redução de 60% (só se o curso for educação formal/extensão de IES)", False)
    fator = 0.4 if reducao else 1.0
    s = df[["ano", "pis_cofins", "cbs", "ibs", "iss"]].copy()
    s.loc[s["ano"] > 2026, ["cbs", "ibs"]] *= fator
    s["total"] = s["pis_cofins"] + s["cbs"] + s["ibs"] + s["iss"]
    s["sobre valor"] = s["total"] * valor
    st.dataframe(
        s.rename(columns={"ano": "Ano", "pis_cofins": "PIS/Cofins", "cbs": "CBS", "ibs": "IBS",
                          "iss": "ISS", "total": "Total nominal", "sobre valor": f"Tributos sobre {brl(valor)}"})
        .style.format({k: pct for k in ["PIS/Cofins", "CBS", "IBS", "ISS", "Total nominal"]}
                      | {f"Tributos sobre {brl(valor)}": brl}),
        hide_index=True, use_container_width=True,
    )

with st.expander("Premissas e limites"):
    st.markdown(
        """
- 2027–2028: CBS = referência − 0,1 p.p.; IBS 0,1% (0,05% UF + 0,05% município).
- 2029–2032: IBS = referência plena × 10%, 20%, 30% e 40%; ICMS/ISS a 90%, 80%, 70% e 60%.
- 2033: IBS pleno; ICMS, ISS, DIFAL, ICMS-ST e GNRE extintos.
- Soma nominal das alíquotas, sem efeitos de cálculo por dentro, créditos ou benefícios. O Paraná Competitivo é preservado até 2028 e reduzido proporcionalmente de 2029 a 2032.
"""
    )
