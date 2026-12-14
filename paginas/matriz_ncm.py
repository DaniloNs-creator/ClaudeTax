import pandas as pd
import streamlit as st

from claudetax import calculos as c
from claudetax import dados

st.title("Matriz NCM × CST × cClassTrib")
st.caption(
    "Cadastro por NCM e tipo de operação. O cClassTrib tem 6 dígitos e os 3 primeiros são o CST. "
    "Ponto de partida para 8301/8302: CST 000 / cClassTrib 000001 (tributação integral)."
)

st.warning(
    "Os códigos abaixo são a premissa dos pareceres (marcados H quando não reverificados). Confirme "
    "cada item na tabela oficial vigente do IT 2025.002 antes de parametrizar o ERP.",
    icon="⚠️",
)

COLS = ["NCM", "Produto", "Operação", "CST", "cClassTrib", "Observação"]

if "matriz" not in st.session_state:
    st.session_state.matriz = pd.DataFrame(dados.MATRIZ_NCM, columns=COLS)

arquivo = st.file_uploader("Importar matriz (CSV com as colunas: " + ", ".join(COLS) + ")", type="csv")
if arquivo is not None:
    try:
        novo = pd.read_csv(arquivo, sep=None, engine="python", dtype=str).fillna("")
        faltam = [col for col in COLS if col not in novo.columns]
        if faltam:
            st.error(f"Colunas ausentes: {', '.join(faltam)}")
        else:
            st.session_state.matriz = novo[COLS]
            st.success(f"{len(novo)} linhas importadas.")
    except Exception as e:  # noqa: BLE001
        st.error(f"Não foi possível ler o arquivo: {e}")

editado = st.data_editor(
    st.session_state.matriz,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "Operação": st.column_config.SelectboxColumn(options=dados.OPERACOES),
        "CST": st.column_config.TextColumn(max_chars=3),
        "cClassTrib": st.column_config.TextColumn(max_chars=6),
    },
    key="editor_matriz",
)

validacao = editado.copy()
validacao["Problemas"] = [
    "; ".join(c.validar_classificacao(r["NCM"], r["CST"], r["cClassTrib"])) or "OK"
    for _, r in editado.fillna("").iterrows()
]
erros = validacao[validacao["Problemas"] != "OK"]

a, b, d = st.columns(3)
a.metric("Linhas", len(validacao))
b.metric("Com problema", len(erros))
d.metric("NCMs distintas", validacao["NCM"].nunique())

if len(erros):
    st.subheader("Inconsistências")
    st.dataframe(erros, hide_index=True, use_container_width=True)
else:
    st.success("Nenhuma inconsistência de formato encontrada.")

dup = validacao[validacao.duplicated(subset=["NCM", "Operação"], keep=False)]
if len(dup):
    st.info(f"{len(dup)} linhas repetem a mesma NCM e operação; confira se há conflito de classificação.")

st.download_button(
    "Baixar matriz (CSV)",
    editado.to_csv(index=False, sep=";"),
    file_name="matriz_ncm_cclasstrib.csv",
    mime="text/csv",
)

with st.expander("Checklists (despachante e cadastro)"):
    st.markdown(
        """
**Despachante (Duimp):** NCM do item; fundamento legal (ou regime integral); UF e município de consumo
por item; conferência na API do CST/cClassTrib derivados; envio dos valores calculados ao ERP.

**Cadastro:** tabela versionada; revisão a cada versão da tabela; teste em homologação de importação,
revenda, devolução e bonificação; NCM da Duimp igual à da NF-e de revenda.

**Rejeições:** 1023 (cClassTrib inexistente) e 1024 (classificação incompatível com o CST). Exemplos
recentes: 410036 (descontos incondicionais) e 410037 (importação sem incidência), criados na v1.60.
"""
    )
