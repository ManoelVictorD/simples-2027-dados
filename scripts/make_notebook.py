#!/usr/bin/env python3
"""Gera notebooks/simples-2027.ipynb (executável de ponta a ponta)."""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def md(texto):
    return {"cell_type": "markdown", "metadata": {},
            "source": texto.splitlines(keepends=True)}


def code(texto):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": texto.splitlines(keepends=True)}


nb = {
    "cells": [
        md("# Simples 2027 em dados\n\nDAS do MEI 2026–2033, calendário "
           "dez/2026–mar/2027 e simulação do acerto do regime de caixa "
           "(art. 144-C), com fonte e data por número. Valor sem "
           "confirmação oficial fica em `data/raw/a_verificar.csv` ou "
           "sinalizado como cenário modelado — nunca como fato."),
        code("import json, sys\nfrom pathlib import Path\n"
             "sys.path.insert(0, '../src')\n"
             "from simples_2027_dados.build import build\n"
             "m = build()\nprint(m['agregados'])"),
        md("## DAS do MEI: a parcela fixa nova de 2027\n\nEm 2027 e 2028 "
           "entram CBS de R$ 0,994 e IBS de R$ 0,006 — R$ 1,00 a mais "
           "por mês, além do reajuste do INSS pelo salário mínimo."),
        code("for d in m['das_mei']:\n"
             "    if d['ano'] in (2026, 2027) and "
             "d['atividade'] == 'comercio_servicos':\n"
             "        print(d['ano'], d['total_mensal'], d['status_valor'])"),
        md("## Acerto do regime de caixa\n\nExemplo publicado: "
           "R$ 50 mil recebidos + R$ 120 mil a receber, alíquota "
           "efetiva de 10,56%."),
        code("from simples_2027_dados.finance import acerto_caixa\n"
             "print(acerto_caixa(50000, 120000, 10.56))"),
        md("## Cross-check DuckDB x Polars"),
        code("import duckdb, polars as pl\n"
             "df = pl.DataFrame(m['simulacoes'])\n"
             "con = duckdb.connect(':memory:')\n"
             "# sem pyarrow: INSERT parametrizado (15/12)\n"
             "con.execute('CREATE TABLE s (aliquota_efetiva_pct DOUBLE, "
             "diferenca_reserva DOUBLE)')\n"
             "con.executemany('INSERT INTO s VALUES (?, ?)', "
             "df.select(['aliquota_efetiva_pct', "
             "'diferenca_reserva']).rows())\n"
             "print(con.execute('SELECT aliquota_efetiva_pct, "
             "max(diferenca_reserva) FROM s GROUP BY 1 ORDER BY 1')"
             ".fetchall())"),
        md("## Limites\n\nVer `README.md` (seção Limites) e "
           "`data/raw/a_verificar.csv`: salário mínimo de 2027 sem "
           "valor oficial na coleta e parcelas do MEI de 2029 a 2033 "
           "como cenário modelado de transição."),
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3",
                                "language": "python", "name": "python3"},
                 "language_info": {"name": "python", "version": "3.12"}},
    "nbformat": 4, "nbformat_minor": 5,
}
destino = RAIZ / "notebooks/simples-2027.ipynb"
destino.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
print("notebook gerado:", destino)
