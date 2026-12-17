"""Testes antecipatórios (A109): metamórfico + combinatorial."""

from simples_2027_dados.finance import das_mei, reserva_mensal


def test_metamorfico_reserva():
    assert reserva_mensal(1200.0, 12) == 100.0
    assert reserva_mensal(2400.0, 12) == 2 * reserva_mensal(1200.0, 12)


def test_combinatorial_das_mei_monotonico():
    anterior = -1.0
    for salario in (1412.0, 1518.0, 1621.0, 1800.0):
        valor = das_mei(salario, 5.0, 1.0, 5.0, 0.0, 0.0)["total_mensal"]
        assert valor > anterior
        anterior = valor
