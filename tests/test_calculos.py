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
