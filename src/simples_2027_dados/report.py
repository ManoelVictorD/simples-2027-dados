"""Relatório estático (report/index.html) gerado das métricas.

Sem JavaScript, sem requisição externa, CSP via meta (sem
frame-ancestors — baseline A39: diretiva só de header nunca vai à meta).
"""
from __future__ import annotations

import html
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ROTULOS = {
    "comercio_industria": "Comércio/indústria",
    "servicos": "Serviços",
    "comercio_servicos": "Comércio e serviços",
    "caminhoneiro": "Caminhoneiro (teto ICMS+ISS)",
}


def _brl(v) -> str:
    if v is None:
        return "—"
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render() -> Path:
    m = json.loads((RAIZ / "data/processed/metricas.json")
                   .read_text(encoding="utf-8"))
    a = m["agregados"]
    linhas_das = "".join(
        "<tr>"
        f"<td>{d['ano']}</td><td>{html.escape(ROTULOS[d['atividade']])}</td>"
        f"<td>{_brl(d['inss'])}</td><td>{_brl(d['icms_fixo'])}</td>"
        f"<td>{_brl(d['iss_fixo'])}</td><td>{_brl(d['cbs_fixo'])}</td>"
        f"<td>{_brl(d['ibs_fixo'])}</td>"
        f"<td><strong>{_brl(d['total_mensal'])}</strong></td>"
        f"<td>{html.escape(d['status_valor'].replace('_', ' '))}</td></tr>"
        for d in m["das_mei"] if d["ano"] in (2026, 2027, 2028, 2033))
    linhas_cal = "".join(
        "<tr>"
        f"<td>{html.escape(c['data'])}</td>"
        f"<td>{html.escape(c['evento'])}</td>"
        f"<td>{html.escape(c['quem'])}</td>"
        f"<td>{html.escape(c['tipo'])}</td></tr>"
        for c in m["calendario"])
    ex = a["exemplo_publicado"]
    fontes = "".join(
        f'<li><a href="{html.escape(f["url"], quote=True)}">'
        f'{html.escape(f["titulo"])}</a> — {html.escape(f["editor"])}, '
        f'publicado em {html.escape(f["data_publicacao"])}, '
        f'acessado em {html.escape(f["data_acesso"])}</li>'
        for f in m["fontes"])
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'">
<title>Simples 2027 em dados — relatório</title>
<style>
body{{font-family:Helvetica,Arial,sans-serif;background:#f7f5ee;color:#1a1f1a;margin:0}}
header{{background:#14532d;color:#fff;padding:2.5rem 1.25rem}}
header h1{{margin:0;font-size:2.2rem}} header h1 span{{color:#f59e0b}}
main{{max-width:64rem;margin:0 auto;padding:1.5rem 1.25rem 3rem}}
table{{border-collapse:collapse;width:100%;font-size:.9rem;margin:1rem 0}}
th{{background:#14532d;color:#fff;text-align:left;padding:.5rem}}
td{{border-bottom:1px solid #d8d2c0;padding:.45rem .5rem}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap}}
.kpi{{border:2px solid #14532d;padding:1rem;min-width:10rem;background:#fff}}
.kpi b{{font-size:1.7rem;display:block}}
.aviso{{border-left:6px solid #c2410c;background:#fff7ed;padding:1rem}}
</style>
</head>
<body>
<header><h1>Simples <span>2027</span> em dados</h1>
<p>DAS do MEI, calendário dez/2026–mar/2027 e acerto do regime de caixa,
com fonte e data por número — foto de {html.escape(m['gerado_em'])}.
Valor sem confirmação oficial fica fora da vitrine ou sinalizado como
cenário modelado.</p></header>
<main>
<section class="kpis">
<div class="kpi"><b>{_brl(a['das_2026_comercio_servicos'])}</b>
DAS-MEI comércio e serviços em 2026</div>
<div class="kpi"><b>+{_brl(a['acrescimo_fixo_2027'])}</b>
parcela fixa nova de CBS/IBS em 2027</div>
<div class="kpi"><b>{a['eventos_calendario']}</b>
prazos e vigências no calendário</div>
<div class="kpi"><b>{_brl(ex['diferenca_reserva'])}</b>
reserva do exemplo publicado do acerto</div>
</section>
<h2>DAS do MEI por atividade (salário mínimo de 2026 como base)</h2>
<p>A parcela do INSS é 5% do salário mínimo (12% para o caminhoneiro);
o total de 2027 em diante muda com o salário mínimo oficial do ano.
Linhas de 2033 são cenário modelado de transição, não valor oficial.</p>
<table><thead><tr><th>Ano</th><th>Atividade</th><th>INSS</th><th>ICMS</th>
<th>ISS</th><th>CBS</th><th>IBS</th><th>Total/mês</th><th>Status</th></tr>
</thead><tbody>{linhas_das}</tbody></table>
<h2>O acerto do regime de caixa (art. 144-C)</h2>
<p>No exemplo publicado — R$ 50 mil recebidos em dezembro e R$ 120 mil
a receber em 31/12, alíquota efetiva de 10,56% — o DAS de dezembro
salta de {_brl(ex['das_sem_acerto'])} para {_brl(ex['das_com_acerto'])},
{str(ex['multiplo']).replace('.', ',')}x, com vencimento em 20/01/2027.
Não é imposto novo: é antecipação — o recebimento em 2027 não entra de
novo na receita. A simulação completa por faixa de recebível está em
<code>data/processed/simulacao.csv</code>.</p>
<h2>Calendário dez/2026–mar/2027</h2>
<table><thead><tr><th>Data</th><th>Evento</th><th>Quem</th><th>Tipo</th>
</tr></thead><tbody>{linhas_cal}</tbody></table>
<div class="aviso"><h3>Leitura honesta</h3>
<p>O salário mínimo de 2027 não estava oficializado na coleta, e os
valores fixos do MEI de 2029 a 2033 ainda não foram publicados: os
totais desses anos são fórmula e cenário, nunca fato. A simulação do
acerto usa alíquota efetiva informada; a apuração real depende da
RBT12, do anexo e do fator r. Confirme com a sua contabilidade antes
de decidir.</p></div>
<h2>Fontes</h2><ul>{fontes}</ul>
<p>Dataset v{html.escape(m['versao'])} · gerado em
{html.escape(m['gerado_em'])} · reproduzível com
<code>python scripts/build_dataset.py</code>.</p>
</main>
</body>
</html>
"""
    destino = RAIZ / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8")
    return destino
