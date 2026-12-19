"""Elevação 16/12/2026 (onda 1, fila sistêmica): frescor de dados,
innerHTML escapado, acessibilidade estática, snapshot estrutural
(visual), orçamento de performance. Axe real roda no job `axe` do CI
(scripts/axe-check.mjs); mutação no workflow mutacao.yml (mutmut)."""
import json
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDADE_DIAS = 180
DADOS = ROOT / "data/processed/metricas.json"


def _html():
    return (ROOT / "docs/index.html").read_text(encoding="utf-8")


def _app_js():
    return (ROOT / "docs/app.js").read_text(encoding="utf-8")


def test_frescor_dados_dentro_da_validade():
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    gerado = date.fromisoformat(str(dados["gerado_em"])[:10])
    idade = (date.today() - gerado).days
    assert 0 <= idade <= VALIDADE_DIAS, (
        f"dados gerados em {gerado} com {idade} dias; validade "
        f"{VALIDADE_DIAS} dias — atualizar a base e gerado_em"
    )


def test_innerhtml_so_com_escape_ou_html_proprio():
    js = _app_js()
    assert "function esc(" in js
    for entidade in ("&amp;", "&lt;", "&gt;", "&quot;", "&#39;"):
        assert entidade in js, f"esc() sem escape de {entidade}"
    assert "innerHTML +=" not in js
    # interpolação em template literal só escapada: ${esc(...)} ou
    # variável já escapada/numérica formatada — nunca campo cru de dado
    for interp in re.findall(r"\$\{([^}]*)\}", js):
        assert not re.match(r"\s*[A-Za-z_$][\w$]*\.[A-Za-z_$]", interp) or "esc(" in interp, interp
    assert "eval(" not in js and "document.write" not in js


class _Estrutura(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for nome, valor in attrs:
            if nome == "id":
                self.ids.append(valor)


def test_snapshot_estrutural_visual():
    parser = _Estrutura()
    parser.feed(_html())
    esperado = json.loads((ROOT / "tests/snapshot_estrutura.json").read_text(encoding="utf-8"))
    assert parser.ids == esperado["ids"], "ids da página mudaram — revisar visual e snapshot"
    assert parser.tags.count("h1") == 1
    assert "main" in parser.tags and "footer" in parser.tags


def test_acessibilidade_estatica():
    html = _html()
    assert 'lang="pt-BR"' in html
    assert "<title>" in html and 'name="viewport"' in html
    for img in re.findall(r"<img\b[^>]*>", html):
        assert "alt=" in img, img
    for campo in re.findall(r"<(?:input|select|textarea)\b[^>]*>", html):
        assert "aria-label" in campo or "id=" in campo, campo
    for botao in re.findall(r"<button\b[^>]*>(.*?)</button>", html, re.S):
        assert re.sub(r"<[^>]+>", "", botao).strip(), "botão sem texto acessível"


def test_orcamento_performance():
    total = sum((ROOT / p).stat().st_size for p in ("docs/index.html", "docs/app.js", "docs/styles.css"))
    # ratchet remedido 2026-12-19: 19267 bytes apos skip-link; budget = medido x 1,05
    assert total <= 20230, f"dashboard com {total} bytes acima do orçamento { 20230 }"


def test_regressao_injecao_log_console_check():
    """CodeQL js/log-injection (19/12/2026): CR e LF removidos antes do log."""
    script = (ROOT / "scripts/console-check.mjs").read_text(encoding="utf-8")
    assert script.count("replace(/") >= 4
    # Onda H3: CR/LF apagados na forma canonica /\n|\r/g por vazio,
    # ultima operacao antes do log (alerta #3 fechado nessa forma).
    assert script.count(r'replace(/\n|\r/g, "")') >= 2
    assert "console.log(`  ${m" not in script
