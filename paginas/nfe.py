import pandas as pd
import streamlit as st

from claudetax import calculos as c
from claudetax import dados
from claudetax.ui import brl

st.title("NF-e: grupo IBS/CBS, devolução e rejeições")
st.caption(
    "NT 2025.002 (v1.60 em produção desde 14/12/2026). Obrigação legal dos campos desde 03/08/2026; a rejeição "
    "automática por ausência do grupo (1115/UB12-10) segue suspensa pelo Ato Técnico Conjunto 1/2026."
)

aba1, aba2, aba3, aba4 = st.tabs(["Grupo IBSCBS do item", "Devolução (finNFe=4)", "Notas de débito", "Rejeições"])

with aba1:
    st.markdown("Calcula os valores do grupo por item e monta um **esboço** do XML para conferência com o emissor.")
    a, b, d = st.columns(3)
    vprod = a.number_input("vProd (R$)", 0.0, value=1_000.0, step=10.0)
    desc = a.number_input("Desconto incondicional (R$)", 0.0, value=0.0, step=10.0)
    vicms = b.number_input("ICMS do item (R$)", 0.0, value=120.0, step=1.0,
                           help="Excluído da base do IBS/CBS (LC 214 art. 12 §2º).")
    outros = b.number_input("Frete/seguro/outras despesas (R$)", 0.0, value=0.0, step=10.0)
    cst = d.text_input("CST", "000", max_chars=3)
    ccl = d.text_input("cClassTrib", "000001", max_chars=6)

    e, f, g = st.columns(3)
    p_cbs = e.number_input("pCBS (%)", 0.0, 30.0, c.CBS_PADRAO_2027 * 100, 0.1) / 100
    p_uf = e.number_input("pIBSUF (%)", 0.0, 30.0, c.IBS_2027_UF * 100, 0.01, format="%.2f") / 100
    p_mun = e.number_input("pIBSMun (%)", 0.0, 30.0, c.IBS_2027_MUN * 100, 0.01, format="%.2f") / 100
    p_red = f.number_input("pRedAliq (%)", 0.0, 100.0, 0.0, 10.0,
                           help="Redução de alíquota de regimes diferenciados (ex.: 60%).") / 100
    p_dif = f.number_input("pDif (%)", 0.0, 100.0, 0.0, 10.0, help="Percentual diferido.") / 100
    cmun = g.text_input("cMunFGIBS (IBGE do município do fato gerador)", "4119152",
                        help="4119152 = Pinhais/PR. Conferir o local de consumo da operação.")

    vbc = vprod - desc + outros - vicms
    gr = c.grupo_ibscbs(vbc, p_uf, p_mun, p_cbs, p_red, p_dif)
    probs = c.validar_classificacao("83024200", cst, ccl)
    if probs:
        st.error("; ".join(probs))

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("vBC", brl(gr["vBC"]))
    k2.metric("vCBS", brl(gr["vCBS"]))
    k3.metric("vIBS (UF + Mun)", brl(gr["vIBS"]))
    k4.metric("Total por fora", brl(gr["vCBS"] + gr["vIBS"]))

    def f4(x: float) -> str:
        return f"{x * 100:.4f}"

    red = ""
    if p_red:
        red = (f"\n          <gRed><pRedAliq>{f4(p_red)}</pRedAliq><pAliqEfet>{{ef}}</pAliqEfet></gRed>")
    dif = ""
    if p_dif:
        dif = "\n          <gDif><pDif>{pd}</pDif><vDif>{vd}</vDif></gDif>"

    def bloco(tag: str, p: float, v: float, ef: float, vd: float) -> str:
        extra = (dif.format(pd=f4(p_dif), vd=f"{vd:.2f}") if p_dif else "") + (red.format(ef=f4(ef)) if p_red else "")
        return f"<{tag}>\n          <p{tag[1:]}>{f4(p)}</p{tag[1:]}>{extra}\n          <v{tag[1:]}>{v:.2f}</v{tag[1:]}>\n        </{tag}>"

    xml = f"""<IBSCBS>
  <CST>{cst}</CST>
  <cClassTrib>{ccl}</cClassTrib>
  <gIBSCBS>
    <vBC>{gr['vBC']:.2f}</vBC>
        {bloco('gIBSUF', p_uf, gr['vIBSUF'], gr['pAliqEfetUF'], gr['vDifUF'])}
        {bloco('gIBSMun', p_mun, gr['vIBSMun'], gr['pAliqEfetMun'], gr['vDifMun'])}
    <vIBS>{gr['vIBS']:.2f}</vIBS>
        {bloco('gCBS', p_cbs, gr['vCBS'], gr['pAliqEfetCBS'], gr['vDifCBS'])}
  </gIBSCBS>
</IBSCBS>
<!-- ide/cMunFGIBS = {cmun} -->"""
    st.code(xml, language="xml")
    st.warning(
        "Esboço para conferência. A ordem e os nomes exatos das tags devem ser validados contra o XSD do pacote "
        "de liberação vigente (Pacote 010i v1.02 citado para a v1.60). Grupos como gRedBC, gEstornoCred, "
        "gTransfCred e indicadores de compra governamental não estão no esboço.",
        icon="⚠️",
    )
    with st.expander("Totais IBSCBSTot (grupo W03)"):
        st.markdown(
            """
- `vBCIBSCBS` (W35): a NT tornou facultativo, mas o schema do Pacote 010i v1.02 ainda o exige.
- `gIBS` com `gIBSUF` (vDif, vDevTrib, vIBSUF), `gIBSMun` (vDif, vDevTrib, vIBSMun), `vIBS`, `vCredPres`, `vCredPresCondSus`.
- `gCBS` com `vDif`, `vDevTrib`, `vCBS`, `vCredPres`, `vCredPresCondSus`.
- `vNFTot` passa a ser exigido com IBSCBSTot e igual à soma dos `vItem` (W60-05/W60-10): homologação 29/03/2027, produção 26/04/2027.
- Novo DANFE (NT 2026.010 v1.10): bloco "Total do IBS/CBS/IS" e preço com tributos; `vNFTot` só em NF-e a partir de 01/01/2027. Não altera o XML autorizado.
"""
        )

with aba2:
    st.markdown(
        "Desde **16/11/2026** (NT v1.53): a devolução referencia a nota de origem **na raiz (refNFe, uma só nota)** "
        "**ou** **por item (DFeReferenciado)**, nunca os dois. A devolução repete CST/cClassTrib da nota original."
    )
    x, y, z = st.columns(3)
    q_raiz = x.number_input("Notas em refNFe na raiz", 0, 10, 1)
    q_itens = y.number_input("Itens com DFeReferenciado", 0, 990, 0)
    tot_itens = z.number_input("Total de itens devolvidos", 1, 990, 3)
    erros = c.validar_devolucao(q_raiz, q_itens, tot_itens)
    if erros:
        for cod, msg in erros:
            st.error(f"Rejeição {cod}: {msg}")
    else:
        st.success("Estrutura de referência compatível com a regra da v1.53.")
    st.markdown(
        """
| Cenário | Como referenciar |
|---|---|
| Devolução de itens de **uma** nota | refNFe na raiz com a chave da nota de origem |
| Devolução de itens de **várias** notas | DFeReferenciado em **cada item**, com a chave e o nº do item de origem; sem refNFe |
| Devolução parcial | Quantidades e valores proporcionais; IBS/CBS proporcionais ao item original (pDevTrib, quando aplicável) |
"""
    )
    st.caption("Nome exato das tags internas do DFeReferenciado (refDFe/nItem ou chaveAcesso/nItem) não confirmado: conferir no XSD.")

with aba3:
    st.markdown("Tipos de nota de débito (tpNFDebito) e situação após a v1.60.")
    st.dataframe(pd.DataFrame(dados.NOTAS_DEBITO, columns=["Tipo", "Descrição", "Situação"]),
                 hide_index=True, use_container_width=True)
    st.caption("Descrições conforme NT 2025.002; confira a redação no anexo da versão vigente antes de parametrizar.")

with aba4:
    rej = pd.DataFrame(dados.REJEICOES, columns=["Código", "Regra", "Descrição", "Vigência"])
    busca = st.text_input("Buscar rejeição", placeholder="ex.: 1024, devolução, vNFTot")
    if busca:
        m = rej.apply(lambda r: busca.lower() in " ".join(map(str, r.values)).lower(), axis=1)
        rej = rej[m]
    st.dataframe(rej, hide_index=True, use_container_width=True)

    st.subheader("Cronograma das NTs")
    st.dataframe(pd.DataFrame([
        ("NT 2025.002 v1.60", "Notas de débito 03/08 bloqueadas, tipo 09, crédito de sucessão 05", "Produção 14/12/2026; etapas em 22/03 e 26/04/2027"),
        ("NT 2026.008 v1.02", "vUnComLiq, vProdLiq, vProdLiqTot, vICMSPrevisto", "Produção 14/12/2026; NB01-30 e 1281 em 01/03/2027"),
        ("NT 2026.006", "Base do split e vínculo de pagamento; evento 110300", "Produção 14/12/2026 (não exigido em 2026)"),
        ("NT 2026.005", "Campos do Simples Nacional", "Produção 14/12/2026"),
        ("NT 2026.002 v1.11", "DANFE simplificado; I08-180, BA02-35, VC02-40", "Produção 14/12/2026"),
        ("NT 2026.007 v1.10", "Validação cadastral (LCC-RFB, CCC); NF-e sem IE", "Produção 16/11/2026"),
        ("NT 2026.010 v1.10", "Novo DANFE com total IBS/CBS/IS", "Produção até 01/2027 (dia não fixado)"),
        ("NT 2026.011 v1.00", "14 novos eventos da reforma", "Homolog. 11/01, produção 18/01/2027; 2ª fase 08/03 e 05/04/2027"),
    ], columns=["NT", "Conteúdo", "Datas"]), hide_index=True, use_container_width=True)
