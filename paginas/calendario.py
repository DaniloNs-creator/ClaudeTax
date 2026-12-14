import pandas as pd
import plotly.express as px
import streamlit as st

from claudetax import dados
from claudetax.ui import hoje

st.title("Calendário de obrigações")
st.caption("Ato Conjunto 4/2026 alterado pelo Ato Conjunto 7/2026, NTs da NF-e e marcos da transição.")

df = pd.DataFrame(dados.CALENDARIO, columns=["Data", "Obrigação", "Situação", "Observação"])
df["Data"] = pd.to_datetime(df["Data"])
df["Faltam (dias)"] = (df["Data"].dt.date - hoje()).apply(lambda d: d.days)
df["Status"] = df["Faltam (dias)"].apply(lambda d: "Vencido/em vigor" if d < 0 else ("Próximos 30 dias" if d <= 30 else "Futuro"))

c1, c2 = st.columns(2)
status = c1.multiselect("Status", df["Status"].unique().tolist(), default=df["Status"].unique().tolist())
situacao = c2.multiselect("Situação", ["Confirmado", "A confirmar", "Não se aplica"], default=["Confirmado", "A confirmar"])
f = df[df["Status"].isin(status) & df["Situação"].isin(situacao)].sort_values("Data")

st.dataframe(
    f[["Data", "Faltam (dias)", "Status", "Obrigação", "Situação", "Observação"]],
    hide_index=True,
    use_container_width=True,
    column_config={"Data": st.column_config.DateColumn(format="DD/MM/YYYY")},
)

perto = f[(f["Data"] >= pd.Timestamp("2026-07-01")) & (f["Data"] <= pd.Timestamp("2027-07-01"))]
if len(perto):
    fig = px.scatter(perto, x="Data", y="Situação", color="Status", hover_name="Obrigação", height=300)
    fig.update_traces(marker=dict(size=14))
    fig.add_vline(x=pd.Timestamp(hoje()).timestamp() * 1000, line_dash="dash", annotation_text="hoje")
    fig.update_layout(margin=dict(t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

st.download_button("Baixar CSV", f.to_csv(index=False, sep=";", date_format="%d/%m/%Y"), "calendario.csv")
