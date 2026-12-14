import pandas as pd
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl

st.title("Crédito presumido de CBS sobre o estoque de 31/12/2026")
st.caption(
    "LC 214/2025 art. 381; Decreto 12.955/2026 arts. 605–613 (alterado pelo Decreto 13.194/2026). "
    "Crédito só contra débitos de CBS, sem ressarcimento e sem uso contra o IBS."
)

st.info(
    "**Para a Häfele (Lucro Real não cumulativo), a maior parte do estoque tende a NÃO ser elegível**, porque já "
    "gerou crédito de PIS/Cofins. Sobram as hipóteses II (ST/monofásico listado) e III (vedação parcial). "
    "Mesmo assim, o inventário por item em 31/12/2026 é necessário para comprovar a análise.",
    icon="ℹ️",
)

with st.expander("Regras (resumo)", expanded=False):
    st.markdown(
        """
| Tema | Regra |
|---|---|
| Quem | Contribuinte do regime regular da CBS com estoque em 01/01/2027 nas hipóteses do art. 381 |
| Hipótese I | Regime cumulativo de PIS/Cofins em 31/12/2026, para estoque sem apuração de crédito |
| Hipótese II | Bens sujeitos a ST ou monofasia listados nas alíneas "a" a "e" (monofasia isolada não basta) |
| Hipótese III | Parcela sujeita à vedação parcial de crédito das Leis 10.637/2002 e 10.833/2003 |
| Bens | Novos, comprados no País ou importados, para revenda, produção ou serviço |
| Fora | Alíquota zero, isenção, suspensão, não incidência; uso e consumo; imobilizado; usados |
| Base nacional | Custo de aquisição (critério do IRPJ) × **9,25%** |
| Base importado | **PIS/Cofins-Importação efetivamente pagos**, sem o adicional da Cofins-Importação |
| Prazo | Apuração e apropriação até **30/06/2027** |
| Uso | **12 parcelas mensais iguais**, a partir do período seguinte à apropriação |
| Depois | Devolução de bem do estoque de abertura exige estorno (art. 611); direito extingue em 5 anos (art. 383) |
| Guarda | Livro de Inventário e memória de cálculo por item por 5 anos |
"""
    )

COLS = ["Código", "NCM", "Descrição", "Origem", "Hipótese", "Quantidade", "Custo unitário",
        "PIS/Cofins-Imp pagos (total)", "Fração vedada (hip. III)"]
hipoteses = list(c.HIPOTESES_ESTOQUE.keys())
if "estoque" not in st.session_state:
    st.session_state.estoque = pd.DataFrame(
        [
            ["A001", "8302.42.00", "Puxador alumínio", "Importado", hipoteses[3], 5_000, 12.0, 7_050.0, 1.0],
            ["A002", "8302.10.00", "Dobradiça 35 mm", "Importado", hipoteses[3], 20_000, 4.5, 10_575.0, 1.0],
            ["B010", "7318.15.00", "Parafuso (ex.: item em ST)", "Nacional", hipoteses[1], 10_000, 0.8, 0.0, 1.0],
            ["C200", "3926.30.00", "Acessório plástico", "Nacional", hipoteses[2], 3_000, 6.0, 0.0, 0.3],
        ],
        columns=COLS,
    )

up = st.file_uploader("Importar inventário (CSV com as colunas da tabela)", type="csv", key="up_estoque")
if up is not None:
    try:
        st.session_state.estoque = pd.read_csv(up, sep=None, engine="python")[COLS]
    except Exception as e:  # noqa: BLE001
        st.error(f"Arquivo inválido: {e}")

inv = st.data_editor(
    st.session_state.estoque, num_rows="dynamic", use_container_width=True, key="ed_estoque",
    column_config={
        "Origem": st.column_config.SelectboxColumn(options=["Nacional", "Importado"]),
        "Hipótese": st.column_config.SelectboxColumn(options=hipoteses, width="large"),
        "Fração vedada (hip. III)": st.column_config.NumberColumn(min_value=0.0, max_value=1.0, step=0.05),
    },
)
inv = inv.dropna(subset=["Quantidade", "Custo unitário"]).copy()
inv["Custo total"] = inv["Quantidade"] * inv["Custo unitário"]
inv["Crédito"] = [
    c.credito_estoque_item(r["Origem"], r["Hipótese"], r["Custo total"],
                           float(r["PIS/Cofins-Imp pagos (total)"] or 0), float(r["Fração vedada (hip. III)"] or 0))
    for _, r in inv.iterrows()
]
total = float(inv["Crédito"].sum())
elegivel = inv[inv["Crédito"] > 0]

k1, k2, k3 = st.columns(3)
k1.metric("Estoque inventariado", brl(inv["Custo total"].sum()))
k2.metric("Itens elegíveis", f"{len(elegivel)} de {len(inv)}")
k3.metric("Crédito presumido total", brl(total))

st.subheader("Memória de cálculo por item")
st.dataframe(
    inv[["Código", "NCM", "Descrição", "Origem", "Hipótese", "Custo total", "PIS/Cofins-Imp pagos (total)", "Crédito"]]
    .style.format({"Custo total": brl, "PIS/Cofins-Imp pagos (total)": brl, "Crédito": brl}),
    hide_index=True, use_container_width=True,
)

st.subheader("Cronograma de uso")
meses = {"01/2027": 1, "02/2027": 2, "03/2027": 3, "04/2027": 4, "05/2027": 5, "06/2027": 6}
apr = st.select_slider("Mês da apropriação (até 06/2027)", options=list(meses), value="01/2027")
parc = c.parcelas_estoque(total, meses[apr])
if parc:
    pdf = pd.DataFrame(parc, columns=["Competência", "Parcela de CBS"])
    st.dataframe(pdf.style.format({"Parcela de CBS": brl}), hide_index=True, use_container_width=True)
    st.caption("Apropriar cedo antecipa o uso; o prazo final de apropriação é 30/06/2027.")
else:
    st.write("Sem crédito elegível com os dados informados.")

st.download_button("Baixar memória de cálculo (CSV)", inv.to_csv(index=False, sep=";", decimal=","),
                   "credito_estoque_memoria.csv")

st.subheader("Providências até 31/12/2026")
for i, t in enumerate([
    "Congelar o inventário em 31/12/2026 por item/NCM, com custo e PIS/Cofins-Importação pagos por Duimp/DI.",
    "Classificar cada item na hipótese do art. 605 (ou não elegível) e guardar a justificativa.",
    "Separar mercadoria registrada em dez/2026 (ainda paga PIS/Cofins-Importação) e ainda em estoque em 31/12.",
    "Registrar no Livro de Inventário e guardar a memória por 5 anos.",
    "Controlar devoluções de itens do estoque de abertura para estornar o crédito (art. 611).",
], 1):
    st.checkbox(f"{i}. {t}", key=f"prov_est_{i}")
