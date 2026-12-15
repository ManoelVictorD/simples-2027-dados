#!/usr/bin/env python3
"""Análise cross-engine: DuckDB x Polars sobre data/processed/metricas.json."""
import json
from pathlib import Path

import duckdb
import polars as pl

RAIZ = Path(__file__).resolve().parents[1]
m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
sim = pl.DataFrame(m["simulacoes"])
con = duckdb.connect(":memory:")
# Sem pyarrow (to_arrow exigia a dependência removida em 15/12):
# INSERT parametrizado só com as colunas consultadas.
con.execute(
    "CREATE TABLE sim (aliquota_efetiva_pct DOUBLE, "
    "a_receber_31_12 DOUBLE, diferenca_reserva DOUBLE)"
)
con.executemany(
    "INSERT INTO sim VALUES (?, ?, ?)",
    [
        (s["aliquota_efetiva_pct"], s["a_receber_31_12"],
         s["diferenca_reserva"])
        for s in m["simulacoes"]
    ],
)
top = con.execute(
    "SELECT aliquota_efetiva_pct, a_receber_31_12, diferenca_reserva "
    "FROM sim ORDER BY diferenca_reserva DESC LIMIT 3").fetchall()
print("Maiores reservas do acerto (DuckDB):", top)
print("Mediana da diferença de reserva (Polars):",
      sim["diferenca_reserva"].median())
assert top[0][2] == m["agregados"]["maior_diferenca_reserva"]
das = pl.DataFrame(m["das_mei"])
print("Fixos de consumo 2027 por atividade (Polars):",
      das.filter(pl.col("ano") == 2027)
         .select(["atividade", "fixos_consumo"]).rows())
print("cross-engine OK")
