"""Build reproduzível: valida os CSVs brutos, calcula DAS do MEI e
simulação do acerto com DuckDB + Polars (cross-check) e gera
data/processed/ + metricas.json.

Um comando:  python scripts/build_dataset.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import __version__
from .finance import acerto_caixa, das_mei, reserva_mensal
from .validate import validar_tudo

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
PROCESSED = RAIZ / "data" / "processed"
# Salário mínimo oficial de 2026 (Decreto nº 12.797/2025). É a base do
# exemplo congelado; 2027 em diante entra pela fórmula na demo.
SALARIO_MINIMO_2026 = 1621.0


def _das_tabela(dados: dict) -> list[dict]:
    saida = []
    for p in dados["das_mei_parcelas.csv"]:
        r = das_mei(SALARIO_MINIMO_2026,
                    float(p["inss_pct_salario_minimo"]),
                    float(p["icms_fixo"]), float(p["iss_fixo"]),
                    float(p["cbs_fixo"]), float(p["ibs_fixo"]))
        saida.append({
            "ano": int(p["ano"]),
            "atividade": p["atividade"],
            "inss_pct_salario_minimo": float(p["inss_pct_salario_minimo"]),
            "icms_fixo": float(p["icms_fixo"]),
            "iss_fixo": float(p["iss_fixo"]),
            "cbs_fixo": float(p["cbs_fixo"]),
            "ibs_fixo": float(p["ibs_fixo"]),
            "status_valor": p["status_valor"],
            "fonte_id": p["fonte_id"],
            "obs": p["obs"],
            **r,
        })
    saida.sort(key=lambda s: (s["ano"], s["atividade"]))
    return saida


def _simulacoes(dados: dict) -> list[dict]:
    saida = []
    for c in dados["simulacao_cenarios.csv"]:
        r = acerto_caixa(float(c["recebido_dezembro"]),
                         float(c["a_receber_31_12"]),
                         float(c["aliquota_efetiva_pct"]))
        saida.append({
            "recebido_dezembro": float(c["recebido_dezembro"]),
            "a_receber_31_12": float(c["a_receber_31_12"]),
            "aliquota_efetiva_pct": float(c["aliquota_efetiva_pct"]),
            "rotulo": c["rotulo"],
            **r,
            "reserva_em_1_mes": reserva_mensal(r["diferenca_reserva"], 1),
            "reserva_em_2_meses": reserva_mensal(r["diferenca_reserva"], 2),
        })
    saida.sort(key=lambda s: (s["aliquota_efetiva_pct"],
                              s["a_receber_31_12"]))
    return saida


def _cross_check_duckdb_polars(das: list[dict],
                               simulacoes: list[dict],
                               dados: dict) -> dict:
    """Agregações refeitas em DuckDB e Polars; divergência quebra o build."""
    import duckdb
    import polars as pl

    df = pl.DataFrame(das)
    fixos_polars = df.filter(pl.col("ano") == 2027)["fixos_consumo"].sum()
    con = duckdb.connect(":memory:")
    # Sem pyarrow: to_arrow() exigia a dependência removida (15/12).
    # As linhas entram no DuckDB por INSERT parametrizado, só com as
    # colunas agregadas; o cross-check DuckDB x Polars é o mesmo.
    con.execute(
        "CREATE TABLE das (ano INTEGER, fixos_consumo DOUBLE, "
        "status_valor VARCHAR)"
    )
    con.executemany(
        "INSERT INTO das VALUES (?, ?, ?)",
        [(d["ano"], d["fixos_consumo"], d["status_valor"]) for d in das],
    )
    fixos_duck, n_confirmado, n_modelado = con.execute(
        "SELECT (SELECT sum(fixos_consumo) FROM das WHERE ano = 2027), "
        "(SELECT count(*) FROM das WHERE status_valor = 'confirmado'), "
        "(SELECT count(*) FROM das WHERE status_valor = 'modelado_transicao')"
    ).fetchall()[0]
    if abs(fixos_polars - fixos_duck) > 1e-9:
        raise RuntimeError("DuckDB e Polars divergem nos fixos de 2027")

    sim = pl.DataFrame(simulacoes)
    con.execute("CREATE TABLE sim (diferenca_reserva DOUBLE)")
    con.executemany(
        "INSERT INTO sim VALUES (?)",
        [(s["diferenca_reserva"],) for s in simulacoes],
    )
    maior_diferenca_duck = con.execute(
        "SELECT max(diferenca_reserva) FROM sim").fetchall()[0][0]
    if abs(sim["diferenca_reserva"].max() - maior_diferenca_duck) > 1e-9:
        raise RuntimeError("DuckDB e Polars divergem na simulação")

    exemplo = next(s for s in simulacoes
                   if s["a_receber_31_12"] == 120000
                   and s["aliquota_efetiva_pct"] == 10.56)
    das_2026 = {d["atividade"]: d["total_mensal"] for d in das
                if d["ano"] == 2026}
    das_2027 = {d["atividade"]: d["total_mensal"] for d in das
                if d["ano"] == 2027}
    return {
        "anos_cobertos": sorted({d["ano"] for d in das}),
        "linhas_das": len(das),
        "linhas_confirmadas": n_confirmado,
        "linhas_modeladas": n_modelado,
        "eventos_calendario": len(dados["calendario.csv"]),
        "cenarios_simulacao": len(simulacoes),
        "itens_a_verificar": len(dados["a_verificar.csv"]),
        "salario_minimo_exemplo": SALARIO_MINIMO_2026,
        "das_2026_comercio_servicos": das_2026["comercio_servicos"],
        "das_2027_comercio_servicos_sm2026": das_2027["comercio_servicos"],
        "acrescimo_fixo_2027": round(
            das_2027["comercio_servicos"] - das_2026["comercio_servicos"], 2),
        "exemplo_publicado": {
            "das_sem_acerto": exemplo["das_sem_acerto"],
            "das_com_acerto": exemplo["das_com_acerto"],
            "diferenca_reserva": exemplo["diferenca_reserva"],
            "multiplo": exemplo["multiplo"],
        },
        "maior_diferenca_reserva": maior_diferenca_duck,
    }


def build(gerado_em: str = "2026-12-14") -> dict:
    dados = validar_tudo(RAW)
    das = _das_tabela(dados)
    simulacoes = _simulacoes(dados)
    agregados = _cross_check_duckdb_polars(das, simulacoes, dados)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    # DuckDB persistido (gerado, não commitado) para exploração.
    import duckdb
    db_path = PROCESSED / "simples2027.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    for nome in ("das_mei_parcelas", "calendario", "fontes", "a_verificar",
                 "simulacao_cenarios"):
        # Nome de tabela só da tupla fixa; caminho escapado como literal
        # SQL (aspa simples duplicada) — nunca interpolação crua.
        caminho_sql = str(RAW / (nome + ".csv")).replace("'", "''")
        con.execute(
            f"CREATE TABLE {nome} AS SELECT * FROM "  # noqa: S608 — tupla fixa + caminho escapado
            f"read_csv_auto('{caminho_sql}', header=true)")
    con.close()

    with open(PROCESSED / "simulacao.csv", "w", newline="",
              encoding="utf-8") as fh:
        campos = list(simulacoes[0].keys())
        w = csv.DictWriter(fh, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(simulacoes)

    hashes = {}
    for nome in sorted(p.name for p in RAW.glob("*.csv")):
        hashes[nome] = hashlib.sha256((RAW / nome).read_bytes()).hexdigest()

    metricas = {
        "dataset": "simples-2027-dados",
        "versao": __version__,
        "gerado_em": gerado_em,
        "salario_minimo_exemplo": SALARIO_MINIMO_2026,
        "agregados": agregados,
        "das_mei": das,
        "calendario": dados["calendario.csv"],
        "simulacoes": simulacoes,
        "fontes": dados["fontes.csv"],
        "a_verificar": dados["a_verificar.csv"],
        "hashes_raw_sha256": hashes,
    }
    (PROCESSED / "metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n", encoding="utf-8")
    return metricas
