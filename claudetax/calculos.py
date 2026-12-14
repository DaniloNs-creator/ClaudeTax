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
