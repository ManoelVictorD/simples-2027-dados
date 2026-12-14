import csv
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _metricas():
    return json.loads((RAIZ / "data/processed/metricas.json")
                      .read_text(encoding="utf-8"))


def test_metricas_estrutura():
    m = _metricas()
    assert m["dataset"] == "simples-2027-dados"
    assert m["agregados"]["anos_cobertos"] == list(range(2026, 2034))
    assert m["agregados"]["linhas_confirmadas"] == 12
    assert m["agregados"]["linhas_modeladas"] == 20


def test_exemplo_publicado_nas_metricas():
    ex = _metricas()["agregados"]["exemplo_publicado"]
    assert ex["das_sem_acerto"] == 5280.0
    assert ex["das_com_acerto"] == 17952.0
    assert ex["diferenca_reserva"] == 12672.0


def test_acrescimo_fixo_2027_e_um_real():
    assert _metricas()["agregados"]["acrescimo_fixo_2027"] == 1.0


def test_simulacao_csv_36_cenarios():
    with open(RAIZ / "data/processed/simulacao.csv", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    assert len(linhas) == 36


def test_hashes_dos_raw_presentes():
    hashes = _metricas()["hashes_raw_sha256"]
    assert set(hashes) == {"fontes.csv", "das_mei_parcelas.csv",
                           "calendario.csv", "simulacao_cenarios.csv",
                           "a_verificar.csv"}
    assert all(len(h) == 64 for h in hashes.values())


def test_duckdb_gerado_tem_tabelas():
    import duckdb
    con = duckdb.connect(str(RAIZ / "data/processed/simples2027.duckdb"),
                         read_only=True)
    tabelas = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
    assert {"das_mei_parcelas", "calendario", "fontes"} <= tabelas
    n = con.execute("SELECT count(*) FROM das_mei_parcelas").fetchone()[0]
    assert n == 32
