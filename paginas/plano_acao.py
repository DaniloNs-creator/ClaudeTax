import pandas as pd
import streamlit as st

from claudetax import dados

st.title("Plano de ação")
st.caption("Consolidado do Parecer Técnico (seção 13) e do Dossiê (seção 17). Marque o que já foi feito.")

if "plano" not in st.session_state:
    p = pd.DataFrame(dados.PLANO_ACAO, columns=["Status", "Prazo", "Ação", "Área"])
    p.insert(0, "Feito", False)
    p["Responsável"] = ""
    p["Notas"] = ""
    st.session_state.plano = p

areas = sorted({a.strip() for linha in st.session_state.plano["Área"] for a in linha.split("/")})
c1, c2 = st.columns(2)
f_status = c1.multiselect("Status", sorted(st.session_state.plano["Status"].unique()))
f_area = c2.multiselect("Área", areas)

vis = st.session_state.plano
if f_status:
    vis = vis[vis["Status"].isin(f_status)]
if f_area:
    vis = vis[vis["Área"].apply(lambda s: any(a in s for a in f_area))]

editado = st.data_editor(
    vis,
    hide_index=True,
    use_container_width=True,
    disabled=["Status", "Prazo", "Ação", "Área"],
    column_config={
        "Feito": st.column_config.CheckboxColumn(width="small"),
        "Ação": st.column_config.TextColumn(width="large"),
    },
    key="editor_plano",
)
st.session_state.plano.loc[editado.index, ["Feito", "Responsável", "Notas"]] = editado[["Feito", "Responsável", "Notas"]]

total = len(st.session_state.plano)
feitos = int(st.session_state.plano["Feito"].sum())
st.progress(feitos / total if total else 0, text=f"{feitos} de {total} ações concluídas")

st.download_button(
    "Baixar plano (CSV)",
    st.session_state.plano.to_csv(index=False, sep=";"),
    "plano_de_acao.csv",
)
st.caption("As marcações ficam só nesta sessão do navegador. Baixe o CSV para guardar.")
