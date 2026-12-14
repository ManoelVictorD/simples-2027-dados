from pathlib import Path

import pytest

from simples_2027_dados.validate import (ErroValidacao, ler_csv,
                                         validar_calendario,
                                         validar_fontes, validar_parcelas,
                                         validar_tudo)

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def test_dataset_real_valida():
    dados = validar_tudo(RAW)
    assert len(dados["das_mei_parcelas.csv"]) == 32
    assert len(dados["calendario.csv"]) == 16


def test_fonte_http_rejeitada():
    linhas = [{"fonte_id": "fonte-x", "titulo": "t", "editor": "e",
               "url": "http://exemplo.com", "data_publicacao": "2026-01-01",
               "data_acesso": "2026-12-14", "tipo": "guia"}]
    with pytest.raises(ErroValidacao):
        validar_fontes(linhas)


def test_parcela_2029_confirmada_rejeitada():
    dados = validar_tudo(RAW)
    linhas = [dict(l) for l in dados["das_mei_parcelas.csv"]]
    for l in linhas:
        if l["ano"] == "2029":
            l["status_valor"] = "confirmado"
    with pytest.raises(ErroValidacao):
        validar_parcelas(linhas, dados["fontes_dict"])


def test_parcela_fonte_desconhecida_rejeitada():
    dados = validar_tudo(RAW)
    linhas = [dict(l) for l in dados["das_mei_parcelas.csv"]]
    linhas[0]["fonte_id"] = "fonte-inexistente"
    with pytest.raises(ErroValidacao):
        validar_parcelas(linhas, dados["fontes_dict"])


def test_calendario_fora_da_janela_rejeitado():
    dados = validar_tudo(RAW)
    linhas = [dict(l) for l in dados["calendario.csv"]]
    linhas[0]["data"] = "2027-05-31"
    with pytest.raises(ErroValidacao):
        validar_calendario(linhas, dados["fontes_dict"])


def test_calendario_fora_de_ordem_rejeitado():
    dados = validar_tudo(RAW)
    linhas = list(reversed(dados["calendario.csv"]))
    with pytest.raises(ErroValidacao):
        validar_calendario(linhas, dados["fontes_dict"])


def test_ler_csv_cabecalho_errado(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a", "c"])


def test_ler_csv_formula_rejeitada(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n=1+1,2\n", encoding="utf-8")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a", "b"])
