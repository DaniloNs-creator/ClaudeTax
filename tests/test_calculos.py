import pytest

from claudetax import calculos as c


def test_importacao_2026_pis_cofins_sobre_va():
    r = c.simular_importacao(100_000, 0.16, 0.05, 0, 0.0, ano=2026)
    assert r.pis == pytest.approx(2_100)
    assert r.cofins == pytest.approx(9_650)
    assert r.cbs == r.ibs == 0


def test_importacao_2027_base_ibs_cbs():
    r = c.simular_importacao(100_000, 0.16, 0.0, 1_500, 0.0, ano=2027)
    assert r.base_ibs_cbs == pytest.approx(117_500)
    assert r.cbs == pytest.approx(117_500 * 0.104)
    assert r.ibs == pytest.approx(117_500 * 0.001)
    assert r.pis == r.cofins == 0


def test_icms_por_dentro():
    r = c.simular_importacao(100_000, 0.0, 0.0, 0, 0.18, ano=2027, icms_base_inclui_ibs_cbs=False)
    assert r.icms == pytest.approx(100_000 / 0.82 * 0.18)


@pytest.mark.parametrize("inclui", [True, False])
def test_preco_2027_mantem_receita_liquida(inclui):
    v = c.preco_venda_ibs_cbs(1_000, 0.12, icms_base_inclui_ibs_cbs=inclui)
    assert v.preco_produto - v.icms == pytest.approx(1_000)
    base_icms = v.preco_produto + (v.cbs + v.ibs if inclui else 0)
    assert v.icms == pytest.approx(base_icms * 0.12)
    assert v.cbs == pytest.approx(1_000 * 0.104)


def test_preco_2026_mantem_receita_liquida():
    v = c.preco_venda_2026(1_000, 0.12, 0.05)
    assert v.preco_produto - v.icms - v.pis_cofins == pytest.approx(1_000)


def test_transicao():
    t = {l["ano"]: l for l in c.aliquotas_transicao(0.105, 0.187)}
    assert t[2027]["cbs"] == pytest.approx(0.104)
    assert t[2027]["ibs"] == pytest.approx(0.001)
    assert t[2030]["ibs"] == pytest.approx(0.0374)
    assert t[2030]["fator_icms_iss"] == 0.8
    assert t[2033]["fator_icms_iss"] == 0


@pytest.mark.parametrize(
    "ncm,cst,ccl,ok",
    [
        ("8302.42.00", "000", "000001", True),
        ("8302.42.00", "410", "410036", True),
        ("8302.42.00", "000", "410036", False),
        ("8302", "000", "00001", False),
        ("83024", "000", "000001", False),
    ],
)
def test_validar_classificacao(ncm, cst, ccl, ok):
    assert (c.validar_classificacao(ncm, cst, ccl) == []) is ok


def test_importacao_por_item_ibs_por_ente():
    r = c.importacao_por_item([{"va": 100_000, "ii": 0.0, "ipi": 0.0, "outros": 0, "icms": 0.0}])[0]
    assert r["cbs"] == pytest.approx(10_400)
    assert r["ibs_uf"] == pytest.approx(50)
    assert r["ibs_mun"] == pytest.approx(50)


def test_preco_por_uf_mantem_receita_e_difal():
    r = c.preco_por_uf(1_000, 0.04, 0.18, 0.0, contribuinte=False, icms_base_inclui_ibs_cbs=False)
    assert r["preco_produto"] - r["icms_origem"] - r["difal"] == pytest.approx(1_000)
    assert r["difal"] / r["icms_origem"] == pytest.approx(0.14 / 0.04)
    contrib = c.preco_por_uf(1_000, 0.04, 0.18, 0.0, contribuinte=True)
    assert contrib["difal"] == 0


def test_credito_estoque():
    assert c.credito_estoque_item("Nacional", "I - regime cumulativo em 31/12/2026", 240_000, 0) == pytest.approx(22_200)
    assert c.credito_estoque_item("Importado", "II - ST/monofásico listado", 100_000, 11_750) == pytest.approx(11_750)
    assert c.credito_estoque_item("Importado", "Não elegível (crédito integral de PIS/Cofins)", 100_000, 11_750) == 0
    p = c.parcelas_estoque(22_200, 6)
    assert len(p) == 12 and p[0] == ("07/2027", 1_850) and p[-1][0] == "06/2028"
    assert sum(v for _, v in c.parcelas_estoque(1_000, 1)) == pytest.approx(1_000)


def test_plano_puc_prazo_e_consumo():
    r = c.plano_puc([{"trimestre": "2026T4", "tributo": "Cofins", "saldo": 500},
                     {"trimestre": "2026T1", "tributo": "PIS", "saldo": 300}], 200)
    assert r["pedidos"][0]["trimestre"] == "2026T1"
    assert r["pedidos"][0]["prazo"] == "31/03/2031"
    assert len(r["consumo"]) == 4 and r["perdido"] == 0


def test_fluxo_caixa_saldo_credor():
    f = c.fluxo_caixa_2027(1_000, 500, 0.1, meses=2)
    assert f[0]["saldo_credor"] == pytest.approx(50)
    assert f[1]["saldo_credor"] == pytest.approx(100)


def test_grupo_ibscbs_reducao_e_diferimento():
    g = c.grupo_ibscbs(1_000, p_red=0.6)
    assert g["vCBS"] == pytest.approx(41.6)
    g2 = c.grupo_ibscbs(1_000, p_dif=0.5)
    assert g2["vCBS"] == pytest.approx(52) and g2["vDifCBS"] == pytest.approx(52)


def test_validar_devolucao():
    assert c.validar_devolucao(1, 0, 3) == []
    assert c.validar_devolucao(0, 3, 3) == []
    assert [e[0] for e in c.validar_devolucao(0, 0, 3)] == ["321"]
    assert "255" in [e[0] for e in c.validar_devolucao(2, 0, 3)]
    assert "1010" in [e[0] for e in c.validar_devolucao(1, 2, 3)]
