import pandas as pd
import streamlit as st

from claudetax import dados

st.title("Mapa normativo")
st.caption("R = reverificado em dez/2026; H = herdado de rodadas anteriores, não reverificado.")

df = pd.DataFrame(dados.MAPA_NORMATIVO, columns=["Norma", "Data", "Assunto", "Relevância", "V"])
c1, c2 = st.columns([3, 1])
busca = c1.text_input("Buscar", placeholder="ex.: estoque, split, Fundo, Duimp")
rel = c2.multiselect("Relevância", sorted(df["Relevância"].unique()))
if busca:
    df = df[df.apply(lambda r: busca.lower() in " ".join(r.values.astype(str)).lower(), axis=1)]
if rel:
    df = df[df["Relevância"].isin(rel)]
st.dataframe(df, hide_index=True, use_container_width=True, height=min(38 * (len(df) + 1), 900))
st.info("Existem dois atos de número 9/2026 (Ato Técnico Conjunto e Ato Conjunto). Cite sempre o tipo completo.")
