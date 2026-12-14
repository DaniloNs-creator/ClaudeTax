import streamlit as st

from claudetax import dados

st.title("Pontos a confirmar")
st.caption("Itens que os próprios documentos marcam como não verificados. Use como lista de diligência.")

for i, item in enumerate(dados.PONTOS_A_CONFIRMAR, 1):
    st.checkbox(f"{i}. {item}", key=f"pend_{i}")

st.divider()
st.info(
    "Este app é apoio técnico. Decisões sobre Fundo de Compensação, crédito de estoque e interpretação "
    "de normas devem passar por parecer jurídico/contábil."
)
