"""Regressao CLS 2026-12-23 (AUD-04): estado inicial so no JavaScript.

Erro real: o cabecalho trazia "dataset" e data vazia; ao preencher
"dataset v1.0.0" e "gerado em 14/12/2026", a linha meta quebrava para
mais uma linha e empurrava o main 21,06 px: CLS local 0,112 em 430 px
e 0,064 em 320 px, acima do orcamento de 0,1. Correcao: estado
inicial pre-renderizado no HTML (meta, KPIs e resultado do acerto
com os valores padrao), identico ao que o app.js escreve; o conteudo
existe sem JavaScript e nada muda de altura na montagem.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")


def test_meta_pre_renderizada():
    assert '<span id="versao">dataset v1.0.0</span>' in HTML
    assert '<span id="gerado">gerado em 14/12/2026</span>' in HTML


def test_kpis_pre_renderizados():
    assert 'id="kpi-das2026">R$&nbsp;87,05</div>' in HTML
    assert 'id="kpi-acrescimo">+R$&nbsp;1,00</div>' in HTML
    assert '<div class="n" id="kpi-eventos">16</div>' in HTML
    assert 'id="kpi-reserva">R$&nbsp;12.672,00</div>' in HTML


def test_resultado_pre_renderizado():
    assert 'id="resultado-acerto" class="resultado">DAS de dezembro' in HTML
