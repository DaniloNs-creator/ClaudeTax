import pandas as pd
import plotly.express as px
import streamlit as st

from claudetax import calculos as c
from claudetax.ui import brl, pct

st.title("Duimp 2027: cálculo item a item")
st.caption(
    "Cada adição da Duimp calcula IBS/CBS por item, com UF e município do local de consumo, que definem "
    "o ente destinatário do IBS. A partir de 27/09/2026 o sistema define CST/cClassTrib pelo fundamento legal; "
    "no regime integral vale o código padrão (CST 000 / cClassTrib 000001)."
)

with st.sidebar:
    st.subheader("Parâmetros 2027")
    cbs = st.number_input("CBS (%)", 0.0, 30.0, c.CBS_PADRAO_2027 * 100, 0.1) / 100
    ibs_uf = st.number_input("IBS UF (%)", 0.0, 30.0, c.IBS_2027_UF * 100, 0.01, format="%.2f") / 100
    ibs_mun = st.number_input("IBS município (%)", 0.0, 30.0, c.IBS_2027_MUN * 100, 0.01, format="%.2f") / 100
    inclui = st.toggle(
        "IBS/CBS na base do ICMS-Importação", value=True,
        help="Confirmado pela SEFA-PR no Boletim 28/2026 a partir de 2027; há controvérsia judicial.",
    )
    st.subheader("Rateio de despesas")
    siscomex = st.number_input("Taxa Siscomex (R$)", 0.0, value=185.0, step=10.0)
    afrmm = st.number_input("AFRMM (R$)", 0.0, value=2_000.0, step=100.0, help="25% do frete marítimo, em regra.")
    outras = st.number_input("CIDE, antidumping e outras na base (R$)", 0.0, value=0.0, step=100.0)
    st.subheader("Caixa")
    taxa = st.number_input("Custo do dinheiro (% a.m.)", 0.0, 10.0, 1.2, 0.1) / 100
    dias = st.number_input("Dias até compensar o crédito", 0, 365, 60, 5)
    oea = st.toggle("Importador OEA (pagamento diferido de IBS/CBS)", False)

st.subheader("1. Adições / itens")
st.caption("Edite, cole do Excel ou importe CSV com as mesmas colunas. Despesas são rateadas pelo valor aduaneiro.")

COLS = ["NCM", "Descrição", "Valor aduaneiro", "II %", "IPI %", "ICMS %", "UF consumo", "Município consumo"]
if "duimp" not in st.session_state:
    st.session_state.duimp = pd.DataFrame(
        [
            ["8302.42.00", "Ferragens para móveis", 120_000.0, 18.0, 0.0, 18.0, "PR", "Pinhais"],
            ["8302.10.00", "Dobradiças", 80_000.0, 18.0, 0.0, 18.0, "PR", "Pinhais"],
            ["8301.40.00", "Fechaduras", 45_000.0, 18.0, 0.0, 18.0, "SP", "São Paulo"],
            ["7318.15.00", "Parafusos", 15_000.0, 14.0, 0.0, 18.0, "PR", "Pinhais"],
        ],
        columns=COLS,
    )
up = st.file_uploader("Importar itens (CSV)", type="csv", key="up_duimp")
if up is not None:
    try:
        novo = pd.read_csv(up, sep=None, engine="python")
        st.session_state.duimp = novo[COLS]
    except Exception as e:  # noqa: BLE001
        st.error(f"Arquivo inválido: {e}")

itens_df = st.data_editor(st.session_state.duimp, num_rows="dynamic", use_container_width=True, key="ed_duimp")
itens_df = itens_df.dropna(subset=["Valor aduaneiro"])
total_va = float(itens_df["Valor aduaneiro"].sum()) or 1.0
despesas = siscomex + afrmm + outras

itens = [
    {
        "ncm": r["NCM"], "descricao": r["Descrição"], "va": r["Valor aduaneiro"],
        "ii": (r["II %"] or 0) / 100, "ipi": (r["IPI %"] or 0) / 100, "icms": (r["ICMS %"] or 0) / 100,
        "outros": despesas * r["Valor aduaneiro"] / total_va,
        "uf_consumo": r["UF consumo"], "mun_consumo": r["Município consumo"],
    }
    for _, r in itens_df.iterrows()
]
res = pd.DataFrame(c.importacao_por_item(itens, cbs, ibs_uf, ibs_mun, inclui))

if res.empty:
    st.info("Inclua ao menos um item.")
    st.stop()

st.subheader("2. Resultado por item")
mostra = res[["ncm", "descricao", "va", "ii_valor", "ipi_valor", "outros", "base_ibs_cbs", "cbs", "ibs_uf",
              "ibs_mun", "base_icms", "icms_valor", "total"]].rename(columns={
    "ncm": "NCM", "descricao": "Descrição", "va": "VA", "ii_valor": "II", "ipi_valor": "IPI",
    "outros": "Despesas", "base_ibs_cbs": "Base IBS/CBS", "cbs": "CBS", "ibs_uf": "IBS UF", "ibs_mun": "IBS Mun",
    "base_icms": "Base ICMS", "icms_valor": "ICMS", "total": "Total tributos"})
moeda = [k for k in mostra.columns if k not in ("NCM", "Descrição")]
st.dataframe(mostra.style.format({k: brl for k in moeda}), hide_index=True, use_container_width=True)

tot = res[["va", "ii_valor", "ipi_valor", "cbs", "ibs_uf", "ibs_mun", "icms_valor", "total"]].sum()
ibs_cbs = tot["cbs"] + tot["ibs_uf"] + tot["ibs_mun"]
creditaveis = ibs_cbs + tot["icms_valor"] + tot["ipi_valor"]
pre_pago = creditaveis - (ibs_cbs if oea else 0)
custo_fin = pre_pago * taxa * dias / 30

k1, k2, k3, k4 = st.columns(4)
k1.metric("IBS + CBS no desembaraço", brl(0 if oea else ibs_cbs), help="Com OEA, o pagamento é diferido.")
k2.metric("ICMS-Importação", brl(tot["icms_valor"]))
k3.metric("Carga sobre o VA", pct(tot["total"] / tot["va"]))
k4.metric("Custo financeiro do crédito", brl(custo_fin), help="Tributos creditáveis pré-pagos × taxa × dias/30.")

st.subheader("3. Destino do IBS (local de consumo)")
st.caption("O IBS-UF vai para a UF de consumo e o IBS-Município para o município informado em cada item.")
dest = res.groupby(["uf_consumo", "mun_consumo"], as_index=False)[["ibs_uf", "ibs_mun"]].sum()
dest.columns = ["UF", "Município", "IBS UF", "IBS Município"]
a, b = st.columns([2, 3])
a.dataframe(dest.style.format({"IBS UF": brl, "IBS Município": brl}), hide_index=True, use_container_width=True)
fig = px.bar(dest.melt(id_vars=["UF", "Município"], var_name="Ente", value_name="R$"),
             x="Município", y="R$", color="Ente", barmode="group", height=280)
fig.update_layout(margin=dict(t=10, b=10))
b.plotly_chart(fig, use_container_width=True)

st.subheader("4. Comparação com a mesma Duimp em 2026")
r26 = sum(
    (lambda r: r.total_tributos)(c.simular_importacao(i["va"], i["ii"], i["ipi"], i["outros"], i["icms"], ano=2026))
    for i in itens
)
st.markdown(
    f"Em 2026 a mesma operação pagaria **{brl(r26)}** de tributos (com PIS/Cofins-Importação de 11,75% "
    f"sobre o VA e IPI de 2026 conforme a coluna). Em 2027: **{brl(tot['total'])}** "
    f"({'+' if tot['total'] >= r26 else ''}{brl(tot['total'] - r26)})."
)
st.caption("Para comparar com IPI de 2026, preencha a coluna IPI % com a alíquota da TIPI vigente.")

st.download_button("Baixar memória de cálculo (CSV)", mostra.to_csv(index=False, sep=";", decimal=","),
                   "duimp_2027_memoria.csv")

with st.expander("Checklist para o despachante e conferência com a NF-e de entrada"):
    st.markdown(
        """
- [ ] NCM do item idêntico ao do cadastro do ERP e ao da NF-e de revenda (rastreabilidade do crédito).
- [ ] Fundamento legal selecionado (ou regime integral, sem fundamento).
- [ ] UF e município do local de consumo por item: erro altera o ente destinatário do IBS.
- [ ] CST/cClassTrib derivados conferidos na **API de consulta** (na 1ª versão não aparecem na tela).
- [ ] Valores de vBC, vIBSUF, vIBSMun e vCBS da Duimp transportados sem alteração para a NF-e de entrada.
- [ ] Divergência de CST/cClassTrib, base ou local de consumo = rejeição e risco de glosa do crédito.
- [ ] Mercadoria registrada em dez/2026 ainda paga PIS/Cofins-Importação; se estiver em estoque em 31/12, ver crédito presumido.
- [ ] Não há split payment na importação; drawback exige ato conjunto de habilitação (LC 214 art. 161).
"""
    )
