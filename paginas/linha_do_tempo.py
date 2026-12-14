import pandas as pd
import streamlit as st

from claudetax import dados

st.title("Linha do tempo da reforma")
st.caption("Da PEC 45/2019 à Resolução do Senado 61/2026.")

df = pd.DataFrame(dados.LINHA_DO_TEMPO, columns=["Data", "Marco", "Efeito"])
df["Data"] = pd.to_datetime(df["Data"])
df["Ano"] = df["Data"].dt.year

anos = sorted(df["Ano"].unique())
sel = st.segmented_control("Ano", anos, selection_mode="multi", default=anos)
busca = st.text_input("Buscar", placeholder="ex.: Duimp, NT, CGIBS")

filtro = df[df["Ano"].isin(sel or anos)]
if busca:
    m = filtro["Marco"].str.contains(busca, case=False) | filtro["Efeito"].str.contains(busca, case=False)
    filtro = filtro[m]

for _, linha in filtro.sort_values("Data", ascending=False).iterrows():
    with st.container(border=True):
        a, b = st.columns([1, 5])
        a.markdown(f"**{linha['Data']:%d/%m/%Y}**")
        b.markdown(f"**{linha['Marco']}**  \n{linha['Efeito']}")
