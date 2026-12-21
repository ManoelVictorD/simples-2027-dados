"""Regressão AUD-04/CLS (21/12/2026).

O "Carregando dados…" em fluxo era removido pelo app.js e os gráficos
SVG entravam sem reserva de altura: main/tabela/controles saltavam
(CLS 0,141 em 768px). Correção: carregando em overlay fixo e
aspect-ratio reservado nos dois gráficos.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_carregando_overlay_fixo_sem_empurrar_conteudo():
    css = (ROOT / "docs/styles.css").read_text(encoding="utf-8")
    assert ".estado-carregando{position:fixed;inset:0" in css


def test_graficos_reservam_proporcao_do_svg():
    css = (ROOT / "docs/styles.css").read_text(encoding="utf-8")
    assert "#grafico-das{aspect-ratio:920/334}" in css
    assert "#grafico-acerto{aspect-ratio:920/320}" in css
