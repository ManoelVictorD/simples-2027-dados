import pytest

from simples_2027_dados.finance import acerto_caixa, das_mei, reserva_mensal


def test_das_2026_comercio():
    r = das_mei(1621.0, 5, 1.0, 0.0, 0.0, 0.0)
    assert r["inss"] == 81.05 and r["total_mensal"] == 82.05


def test_das_2026_servicos():
    assert das_mei(1621.0, 5, 0.0, 5.0, 0.0, 0.0)["total_mensal"] == 86.05


def test_das_2026_misto():
    assert das_mei(1621.0, 5, 1.0, 5.0, 0.0, 0.0)["total_mensal"] == 87.05


def test_das_2027_soma_um_real_de_cbs_ibs():
    r = das_mei(1621.0, 5, 1.0, 5.0, 0.994, 0.006)
    assert r["fixos_consumo"] == 7.0 and r["total_mensal"] == 88.05


def test_das_caminhoneiro_12_pct():
    r = das_mei(1621.0, 12, 1.0, 5.0, 0.0, 0.0)
    assert r["inss"] == 194.52 and r["total_mensal"] == 200.52


def test_das_anual_e_doze_meses():
    r = das_mei(1621.0, 5, 1.0, 5.0, 0.994, 0.006)
    assert r["total_anual"] == round(r["total_mensal"] * 12, 2)


def test_das_rejeita_negativos():
    with pytest.raises(ValueError):
        das_mei(-1, 5, 1, 5, 0, 0)
    with pytest.raises(ValueError):
        das_mei(1621.0, 5, -1, 5, 0, 0)
    with pytest.raises(ValueError):
        das_mei(1621.0, 101, 1, 5, 0, 0)


def test_acerto_exemplo_publicado():
    r = acerto_caixa(50000, 120000, 10.56)
    assert r["das_sem_acerto"] == 5280.0
    assert r["das_com_acerto"] == 17952.0
    assert r["diferenca_reserva"] == 12672.0
    assert r["multiplo"] == 3.4


def test_acerto_sem_a_receber_nao_muda():
    r = acerto_caixa(50000, 0, 10.56)
    assert r["diferenca_reserva"] == 0.0 and r["multiplo"] == 1.0


def test_acerto_so_a_receber():
    r = acerto_caixa(0, 100000, 6.0)
    assert r["das_sem_acerto"] == 0.0 and r["das_com_acerto"] == 6000.0
    assert r["multiplo"] is None and r["pct_a_receber_na_base"] == 100.0


def test_acerto_rejeita_entradas_invalidas():
    with pytest.raises(ValueError):
        acerto_caixa(-1, 0, 6.0)
    with pytest.raises(ValueError):
        acerto_caixa(0, 0, 100.0)


def test_reserva_mensal():
    assert reserva_mensal(12672.0, 2) == 6336.0
    with pytest.raises(ValueError):
        reserva_mensal(100.0, 0)
