"""Cálculos simplificados de IBS/CBS para simulação.

Todas as alíquotas são frações (0,104 = 10,4%). As fórmulas são simplificações
para apoio à decisão e não substituem a apuração oficial. As premissas estão
documentadas em cada função.
"""

from __future__ import annotations

from dataclasses import dataclass

# Alíquotas de 2027 (Resolução do Senado 61/2026; LC 214/2025)
CBS_REFERENCIA_2027 = 0.105
CBS_PADRAO_2027 = 0.104  # referência menos 0,1 p.p.
IBS_2027_UF = 0.0005
IBS_2027_MUN = 0.0005
IBS_2027 = IBS_2027_UF + IBS_2027_MUN

# Ano de teste 2026 (destacado, sem recolhimento)
CBS_TESTE_2026 = 0.009
IBS_TESTE_2026 = 0.001

# PIS/Cofins não cumulativo (até 31/12/2026)
PIS_COFINS_NC = 0.0925
PIS_IMPORTACAO = 0.021
COFINS_IMPORTACAO = 0.0965

# Fração do ICMS/ISS mantida em cada ano (ADCT art. 128)
FATOR_ICMS_ISS = {
    2026: 1.0, 2027: 1.0, 2028: 1.0,
    2029: 0.9, 2030: 0.8, 2031: 0.7, 2032: 0.6, 2033: 0.0,
}


# ---------------------------------------------------------------------------
# Importação
# ---------------------------------------------------------------------------

@dataclass
class ResultadoImportacao:
    ano: int
    valor_aduaneiro: float
    ii: float
    ipi: float
    outros: float
    pis: float
    cofins: float
    cbs: float
    ibs: float
    base_ibs_cbs: float
    icms: float
    base_icms: float
    total_tributos: float
    tributos_creditaveis: float
    custo_financeiro: float

    @property
    def desembolso_desembaraco(self) -> float:
        return self.total_tributos


def simular_importacao(
    valor_aduaneiro: float,
    aliq_ii: float,
    aliq_ipi: float,
    outros: float,
    aliq_icms: float,
    ano: int = 2027,
    aliq_cbs: float = CBS_PADRAO_2027,
    aliq_ibs: float = IBS_2027,
    icms_base_inclui_ibs_cbs: bool = True,
    taxa_mensal: float = 0.0,
    dias_ate_credito: int = 0,
) -> ResultadoImportacao:
    """Tributos devidos no desembaraço de um item importado.

    Premissas:
    * 2026: PIS/Cofins-Importação (2,1% + 9,65%) sobre o valor aduaneiro; IBS/CBS
      sem recolhimento efetivo (ano de teste).
    * 2027 em diante: PIS/Cofins extintos; IBS/CBS "por fora" sobre valor
      aduaneiro + II + IPI + outros (Siscomex, AFRMM, CIDE, antidumping), conforme
      o resumo do parecer.
    * ICMS "por dentro" sobre VA + II + IPI + PIS/Cofins (2026) ou IBS/CBS (2027+,
      se a opção estiver marcada) + outros.
    * Custo financeiro: tributos creditáveis pagos no desembaraço, financiados
      até o aproveitamento do crédito, a juros simples mensais.
    """
    ii = valor_aduaneiro * aliq_ii
    ipi = (valor_aduaneiro + ii) * aliq_ipi

    if ano <= 2026:
        pis = valor_aduaneiro * PIS_IMPORTACAO
        cofins = valor_aduaneiro * COFINS_IMPORTACAO
        cbs = ibs = 0.0
        base_ibs_cbs = 0.0
        soma_icms = valor_aduaneiro + ii + ipi + pis + cofins + outros
    else:
        pis = cofins = 0.0
        base_ibs_cbs = valor_aduaneiro + ii + ipi + outros
        cbs = base_ibs_cbs * aliq_cbs
        ibs = base_ibs_cbs * aliq_ibs
        soma_icms = valor_aduaneiro + ii + ipi + outros
        if icms_base_inclui_ibs_cbs:
            soma_icms += cbs + ibs

    base_icms = soma_icms / (1 - aliq_icms) if aliq_icms < 1 else 0.0
    icms = base_icms * aliq_icms

    total = ii + ipi + pis + cofins + cbs + ibs + icms
    creditaveis = ipi + pis + cofins + cbs + ibs + icms
    custo_fin = creditaveis * taxa_mensal * (dias_ate_credito / 30)

    return ResultadoImportacao(
        ano=ano, valor_aduaneiro=valor_aduaneiro, ii=ii, ipi=ipi, outros=outros,
        pis=pis, cofins=cofins, cbs=cbs, ibs=ibs, base_ibs_cbs=base_ibs_cbs,
        icms=icms, base_icms=base_icms, total_tributos=total,
        tributos_creditaveis=creditaveis, custo_financeiro=custo_fin,
    )


# ---------------------------------------------------------------------------
# Venda (formação de preço)
# ---------------------------------------------------------------------------

@dataclass
class ResultadoVenda:
    regime: str
    receita_liquida: float
    preco_produto: float  # valor do produto na nota (inclui ICMS "por dentro")
    icms: float
    pis_cofins: float
    ipi: float
    cbs: float
    ibs: float
    total_cliente: float

    @property
    def carga_sobre_liquida(self) -> float:
        if self.receita_liquida == 0:
            return 0.0
        return (self.total_cliente - self.receita_liquida) / self.receita_liquida


def preco_venda_2026(receita_liquida: float, aliq_icms: float, aliq_ipi: float) -> ResultadoVenda:
    """Preço em 2026 para manter a receita líquida desejada.

    ICMS por dentro; PIS/Cofins 9,25% "por dentro" com exclusão do ICMS da base
    (Tema 69); IPI por fora (equiparada a industrial). CBS/IBS de teste são
    destacados mas compensados, por isso não entram no preço.
    """
    fator = (1 - aliq_icms) * (1 - PIS_COFINS_NC)
    p = receita_liquida / fator
    icms = p * aliq_icms
    pis_cofins = (p - icms) * PIS_COFINS_NC
    ipi = p * aliq_ipi
    return ResultadoVenda(
        regime="2026 (PIS/Cofins)", receita_liquida=receita_liquida,
        preco_produto=p, icms=icms, pis_cofins=pis_cofins, ipi=ipi,
        cbs=0.0, ibs=0.0, total_cliente=p + ipi,
    )


def preco_venda_ibs_cbs(
    receita_liquida: float,
    aliq_icms: float,
    aliq_cbs: float = CBS_PADRAO_2027,
    aliq_ibs: float = IBS_2027,
    icms_base_inclui_ibs_cbs: bool = True,
    rotulo: str = "2027 (CBS/IBS)",
) -> ResultadoVenda:
    """Preço com IBS/CBS "por fora" para manter a receita líquida desejada.

    * Base do IBS/CBS = valor do produto menos ICMS (LC 214, art. 12, §2º).
    * ICMS por dentro; se a opção estiver marcada, a base do ICMS inclui IBS/CBS
      (leitura do Boletim SEFA-PR 028/2026 citada no dossiê; a confirmar).
    * IPI zerado (exceto ZFM).

    Com t = CBS + IBS e i = ICMS: ICMS = i * (P + t * (P - ICMS)), logo
    ICMS = i * P * (1 + t) / (1 + i * t).
    """
    t = aliq_cbs + aliq_ibs
    i = aliq_icms
    if icms_base_inclui_ibs_cbs:
        fracao_icms = i * (1 + t) / (1 + i * t)
    else:
        fracao_icms = i
    p = receita_liquida / (1 - fracao_icms)
    icms = p * fracao_icms
    base = p - icms
    cbs = base * aliq_cbs
    ibs = base * aliq_ibs
    return ResultadoVenda(
        regime=rotulo, receita_liquida=receita_liquida, preco_produto=p,
        icms=icms, pis_cofins=0.0, ipi=0.0, cbs=cbs, ibs=ibs,
        total_cliente=p + cbs + ibs,
    )


# ---------------------------------------------------------------------------
# Transição 2026–2033
# ---------------------------------------------------------------------------

def aliquotas_transicao(
    cbs_referencia: float = CBS_REFERENCIA_2027,
    ibs_referencia: float = 0.187,
) -> list[dict]:
    """Trajetória simplificada das alíquotas por ano.

    * 2026: teste (CBS 0,9% + IBS 0,1%, compensados).
    * 2027–2028: CBS = referência − 0,1 p.p.; IBS 0,1%.
    * 2029–2032: IBS = referência × (10%, 20%, 30%, 40%); ICMS/ISS a 90%..60%.
    * 2033: IBS pleno; ICMS/ISS extintos.

    A alíquota de referência do IBS após 2028 ainda não foi fixada; o padrão de
    18,7% é a premissa citada no dossiê (Res. CGIBS 14/2026).
    """
    fracao_ibs = {2029: 0.1, 2030: 0.2, 2031: 0.3, 2032: 0.4, 2033: 1.0}
    linhas = []
    for ano in range(2026, 2034):
        if ano == 2026:
            cbs, ibs, obs = CBS_TESTE_2026, IBS_TESTE_2026, "Teste, sem recolhimento"
        elif ano in (2027, 2028):
            cbs, ibs, obs = cbs_referencia - 0.001, IBS_2027, "CBS cobrada; PIS/Cofins extintos"
        else:
            cbs = cbs_referencia
            ibs = ibs_referencia * fracao_ibs[ano]
            obs = "ICMS/ISS extintos" if ano == 2033 else "Transição ICMS/ISS → IBS"
        linhas.append({
            "ano": ano,
            "cbs": cbs,
            "ibs": ibs,
            "fator_icms_iss": FATOR_ICMS_ISS[ano],
            "observacao": obs,
        })
    return linhas


# ---------------------------------------------------------------------------
# Validação de cClassTrib
# ---------------------------------------------------------------------------

def validar_classificacao(ncm: str, cst: str, cclasstrib: str) -> list[str]:
    """Regras básicas: NCM com 8 dígitos, CST com 3, cClassTrib com 6 e prefixo = CST.

    Reproduz em espírito as rejeições 1023 (cClassTrib inexistente, aqui só o
    formato) e 1024 (classificação incompatível com o CST).
    """
    erros: list[str] = []
    ncm_d = "".join(ch for ch in str(ncm or "") if ch.isdigit())
    cst = str(cst or "").strip()
    ccl = str(cclasstrib or "").strip()
    if len(ncm_d) not in (4, 8):
        erros.append("NCM deve ter 8 dígitos (ou 4, para posição)")
    if not (cst.isdigit() and len(cst) == 3):
        erros.append("CST deve ter 3 dígitos")
    if not (ccl.isdigit() and len(ccl) == 6):
        erros.append("cClassTrib deve ter 6 dígitos")
    elif cst and not ccl.startswith(cst):
        erros.append("cClassTrib incompatível com o CST (prefixo ≠ CST; ver rejeição 1024)")
    return erros


# ---------------------------------------------------------------------------
# Importação item a item (Duimp)
# ---------------------------------------------------------------------------

def importacao_por_item(itens: list[dict], aliq_cbs: float = CBS_PADRAO_2027,
                        aliq_ibs_uf: float = IBS_2027_UF, aliq_ibs_mun: float = IBS_2027_MUN,
                        icms_base_inclui_ibs_cbs: bool = True) -> list[dict]:
    """Calcula cada adição/item da Duimp de 2027.

    Cada item: va, ii (fração), ipi (fração), outros (R$ rateados), icms (fração),
    uf_consumo, mun_consumo. Devolve os valores por item, incluindo IBS por ente
    (UF e município do local de consumo, que define o ente destinatário).
    """
    saida = []
    for it in itens:
        va = float(it.get("va") or 0)
        ii = va * float(it.get("ii") or 0)
        ipi = (va + ii) * float(it.get("ipi") or 0)
        outros = float(it.get("outros") or 0)
        base = va + ii + ipi + outros
        cbs = round(base * aliq_cbs, 2)
        ibs_uf = round(base * aliq_ibs_uf, 2)
        ibs_mun = round(base * aliq_ibs_mun, 2)
        aliq_icms = float(it.get("icms") or 0)
        soma = base + (cbs + ibs_uf + ibs_mun if icms_base_inclui_ibs_cbs else 0)
        base_icms = soma / (1 - aliq_icms) if aliq_icms < 1 else 0
        icms = round(base_icms * aliq_icms, 2)
        saida.append({
            **it,
            "ii_valor": round(ii, 2), "ipi_valor": round(ipi, 2), "base_ibs_cbs": round(base, 2),
            "cbs": cbs, "ibs_uf": ibs_uf, "ibs_mun": ibs_mun, "base_icms": round(base_icms, 2),
            "icms_valor": icms, "total": round(ii + ipi + cbs + ibs_uf + ibs_mun + icms, 2),
            "custo_entrada": round(va + ii + outros, 2),
        })
    return saida


# ---------------------------------------------------------------------------
# Preço por UF de destino
# ---------------------------------------------------------------------------

def preco_por_uf(receita_liquida: float, aliq_interestadual: float, aliq_interna_dest: float,
                 fcp_dest: float, contribuinte: bool, aliq_cbs: float = CBS_PADRAO_2027,
                 aliq_ibs: float = IBS_2027, icms_base_inclui_ibs_cbs: bool = True,
                 interna: bool = False) -> dict:
    """Preço 2027 para uma UF de destino, mantendo a receita líquida.

    * Operação interna: ICMS com a alíquota interna do PR.
    * Interestadual a contribuinte: ICMS com a alíquota interestadual (4% para
      importados, Res. Senado 13/2012); o DIFAL fica com o destinatário.
    * Interestadual a não contribuinte: o remetente recolhe o DIFAL
      (interna destino + FCP − interestadual), calculado por dentro sobre a mesma
      base (simplificação de base única).
    * IBS/CBS por fora, base = valor do produto menos ICMS; o IBS vai para a UF e
      o município do destino.
    """
    t = aliq_cbs + aliq_ibs
    i = aliq_interna_dest if interna else aliq_interestadual
    difal = 0.0 if (interna or contribuinte) else max(aliq_interna_dest + fcp_dest - aliq_interestadual, 0.0)
    carga_icms = i + difal
    if icms_base_inclui_ibs_cbs:
        frac = carga_icms * (1 + t) / (1 + carga_icms * t)
    else:
        frac = carga_icms
    p = receita_liquida / (1 - frac)
    icms_total = p * frac
    icms_origem = icms_total * (i / carga_icms) if carga_icms else 0.0
    difal_valor = icms_total - icms_origem
    base = p - icms_total
    cbs = base * aliq_cbs
    ibs = base * aliq_ibs
    return {
        "preco_produto": p, "icms_origem": icms_origem, "difal": difal_valor,
        "cbs": cbs, "ibs": ibs, "total_nota": p + cbs + ibs,
        "carga": (p + cbs + ibs - receita_liquida) / receita_liquida if receita_liquida else 0.0,
    }


# ---------------------------------------------------------------------------
# Crédito presumido de CBS sobre o estoque (LC 214 art. 381; Dec. 12.955 art. 605 ss.)
# ---------------------------------------------------------------------------

HIPOTESES_ESTOQUE = {
    "I - regime cumulativo em 31/12/2026": True,
    "II - ST/monofásico listado": True,
    "III - vedação parcial de crédito": True,
    "Não elegível (crédito integral de PIS/Cofins)": False,
    "Excluído (alíquota zero, isenção, suspensão, imobilizado, usado)": False,
}


def credito_estoque_item(origem: str, hipotese: str, custo: float, pis_cofins_imp_pago: float,
                         fracao_vedada: float = 1.0) -> float:
    """Crédito presumido de um item do inventário de 31/12/2026.

    * Nacional: 9,25% sobre o custo de aquisição.
    * Importado: PIS/Cofins-Importação efetivamente pagos (sem o adicional da Cofins).
    * Hipótese III: só a parcela sujeita à vedação (fracao_vedada).
    """
    if not HIPOTESES_ESTOQUE.get(hipotese, False):
        return 0.0
    if origem.lower().startswith("import"):
        valor = pis_cofins_imp_pago
    else:
        valor = custo * PIS_COFINS_NC
    if hipotese.startswith("III"):
        valor *= fracao_vedada
    return round(valor, 2)


def parcelas_estoque(total: float, mes_apropriacao: int, ano: int = 2027, n: int = 12) -> list[tuple[str, float]]:
    """12 parcelas mensais iguais a partir do período seguinte à apropriação."""
    if total <= 0:
        return []
    base = round(total / n, 2)
    parcelas = []
    m, a = mes_apropriacao, ano
    for k in range(n):
        m += 1
        if m > 12:
            m, a = 1, a + 1
        valor = base if k < n - 1 else round(total - base * (n - 1), 2)
        parcelas.append((f"{m:02d}/{a}", valor))
    return parcelas


# ---------------------------------------------------------------------------
# PUC de PIS/Cofins (IN RFB 2.355/2026)
# ---------------------------------------------------------------------------

def plano_puc(saldos: list[dict], debito_cbs_mensal: float, inicio: tuple[int, int] = (2, 2027)) -> dict:
    """Ordena os pedidos (um por trimestre e por tributo) do mais antigo ao mais novo
    e simula o consumo contra o débito mensal de CBS.

    saldos: [{"trimestre": "2026T1", "tributo": "PIS", "saldo": 1000.0}, ...]
    Prazo de uso: 5 anos contados do fim do trimestre.
    """
    fim_tri = {"T1": (3, 31), "T2": (6, 30), "T3": (9, 30), "T4": (12, 31)}
    pedidos = []
    for s in saldos:
        tri = str(s["trimestre"]).upper().replace(" ", "")
        ano = int(tri[:4])
        mes, dia = fim_tri.get(tri[4:], (12, 31))
        pedidos.append({
            **s, "prazo": f"{dia:02d}/{mes:02d}/{ano + 5}",
            "_ordem": (ano, mes), "_prazo_ano_mes": (ano + 5, mes),
        })
    pedidos.sort(key=lambda p: (p["_ordem"], p["tributo"]))
    restante = [float(p["saldo"]) for p in pedidos]
    m, a = inicio
    consumo = []
    if debito_cbs_mensal > 0 and sum(restante) > 0:
        for _ in range(120):
            disp = debito_cbs_mensal
            usado = 0.0
            for k, p in enumerate(pedidos):
                if restante[k] <= 0 or disp <= 0:
                    continue
                if (a, m) > p["_prazo_ano_mes"]:
                    continue
                u = min(restante[k], disp)
                restante[k] -= u
                disp -= u
                usado += u
            consumo.append({"competencia": f"{m:02d}/{a}", "usado": round(usado, 2),
                            "saldo": round(sum(restante), 2)})
            if sum(restante) <= 0.005:
                break
            m += 1
            if m > 12:
                m, a = 1, a + 1
    for p in pedidos:
        p.pop("_ordem")
        p.pop("_prazo_ano_mes")
    return {"pedidos": pedidos, "consumo": consumo, "perdido": round(sum(restante), 2)}


# ---------------------------------------------------------------------------
# Fluxo de caixa mensal de IBS/CBS em 2027
# ---------------------------------------------------------------------------

def fluxo_caixa_2027(importacoes_mes: float, vendas_mes: float, aliq_total: float,
                     creditos_outros_mes: float = 0.0, meses: int = 12,
                     split_payment: bool = False) -> list[dict]:
    """Fluxo simplificado da apuração mensal não cumulativa de IBS/CBS.

    * Na importação, IBS/CBS são pagos no desembaraço (saída de caixa no mês) e
      viram crédito na apuração do mesmo mês.
    * Nas vendas, o débito do mês é pago no mês seguinte (sem split payment) ou
      retido no recebimento (com split payment, mesmo mês).
    * Saldo credor é carregado para o mês seguinte.
    """
    linhas = []
    saldo_credor = 0.0
    a_pagar_anterior = 0.0
    for m in range(1, meses + 1):
        pago_import = importacoes_mes * aliq_total
        debito = vendas_mes * aliq_total
        creditos = pago_import + creditos_outros_mes + saldo_credor
        liquido = debito - creditos
        if liquido >= 0:
            a_pagar, saldo_credor = liquido, 0.0
        else:
            a_pagar, saldo_credor = 0.0, -liquido
        if split_payment:
            saida = pago_import + a_pagar
        else:
            saida = pago_import + a_pagar_anterior
        linhas.append({
            "mes": f"{m:02d}/2027", "pago_importacao": round(pago_import, 2), "debito_vendas": round(debito, 2),
            "creditos": round(creditos, 2), "apurado": round(a_pagar, 2), "saldo_credor": round(saldo_credor, 2),
            "saida_caixa": round(saida, 2),
        })
        a_pagar_anterior = a_pagar
    return linhas


# ---------------------------------------------------------------------------
# NF-e: grupo IBSCBS de um item
# ---------------------------------------------------------------------------

def grupo_ibscbs(vbc: float, p_ibs_uf: float = IBS_2027_UF, p_ibs_mun: float = IBS_2027_MUN,
                 p_cbs: float = CBS_PADRAO_2027, p_red: float = 0.0, p_dif: float = 0.0) -> dict:
    """Valores do grupo IBSCBS de um item (alíquotas em fração).

    pRedAliq reduz a alíquota (alíquota efetiva = p × (1 − pRedAliq)); pDif difere
    parte do valor. Arredondamento a 2 casas por item.
    """
    ef_uf = p_ibs_uf * (1 - p_red)
    ef_mun = p_ibs_mun * (1 - p_red)
    ef_cbs = p_cbs * (1 - p_red)
    v_uf_bruto = round(vbc * ef_uf, 2)
    v_mun_bruto = round(vbc * ef_mun, 2)
    v_cbs_bruto = round(vbc * ef_cbs, 2)
    dif_uf = round(v_uf_bruto * p_dif, 2)
    dif_mun = round(v_mun_bruto * p_dif, 2)
    dif_cbs = round(v_cbs_bruto * p_dif, 2)
    return {
        "vBC": round(vbc, 2),
        "pIBSUF": p_ibs_uf, "vIBSUF": round(v_uf_bruto - dif_uf, 2), "vDifUF": dif_uf,
        "pIBSMun": p_ibs_mun, "vIBSMun": round(v_mun_bruto - dif_mun, 2), "vDifMun": dif_mun,
        "pCBS": p_cbs, "vCBS": round(v_cbs_bruto - dif_cbs, 2), "vDifCBS": dif_cbs,
        "pAliqEfetUF": ef_uf, "pAliqEfetMun": ef_mun, "pAliqEfetCBS": ef_cbs,
        "vIBS": round(v_uf_bruto - dif_uf + v_mun_bruto - dif_mun, 2),
    }


def validar_devolucao(qtd_refnfe_raiz: int, itens_com_dfe_ref: int, total_itens: int) -> list[tuple[str, str]]:
    """Regra da NT 2025.002 v1.53 (produção desde 16/11/2026) para finNFe=4.

    refNFe na raiz (uma só nota) OU DFeReferenciado por item, nunca os dois.
    Devolve [(código, mensagem)]; lista vazia = aceita.
    """
    erros = []
    if qtd_refnfe_raiz == 0 and itens_com_dfe_ref == 0:
        erros.append(("321", "Devolução sem nota referenciada"))
    if qtd_refnfe_raiz > 1:
        erros.append(("255", "Mais de uma nota referenciada na raiz"))
    if qtd_refnfe_raiz >= 1 and itens_com_dfe_ref > 0:
        erros.append(("1010", "refNFe na raiz e DFeReferenciado nos itens ao mesmo tempo"))
    if qtd_refnfe_raiz == 0 and 0 < itens_com_dfe_ref < total_itens:
        erros.append(("—", "Há itens sem DFeReferenciado; cada item devolvido precisa da chave de origem (conferir regra no XSD/NT)"))
    return erros
