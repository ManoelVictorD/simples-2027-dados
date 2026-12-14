import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _ler(rel):
    return (RAIZ / rel).read_text(encoding="utf-8")


def test_demo_csp_sem_frame_ancestors_e_sem_http():
    html = _ler("docs/index.html")
    assert "Content-Security-Policy" in html
    assert "frame-ancestors" not in html
    assert "http://" not in html


def test_demo_frame_buster_e_console_silencioso():
    js = _ler("docs/app.js")
    assert "window.top !== window.self" in js
    assert "console." not in js


def test_demo_sem_requisicao_externa():
    for rel in ("docs/index.html", "docs/app.js", "docs/styles.css"):
        texto = _ler(rel)
        assert "https://" not in texto or rel == "docs/index.html"
    assert "fetch(" not in _ler("docs/app.js")


def test_relatorio_sem_script_e_com_csp():
    relatorio = _ler("report/index.html")
    assert "<script" not in relatorio
    assert "Content-Security-Policy" in relatorio
    assert "frame-ancestors" not in relatorio
    assert "http://" not in relatorio


def test_data_js_gerado_com_payload():
    dados = _ler("docs/data.js")
    assert dados.startswith("window.DADOS = ")
    assert "das_mei" in dados and "calendario" in dados


def test_favicon_declarado_e_presente():
    # Sem favicon declarado o navegador pede /favicon.ico e o 404 suja o
    # console (A39, auditoria 14/12). Ícone real, local, nas 3 páginas.
    assert (RAIZ / "docs/favicon.svg").is_file()
    for rel in ("docs/index.html", "docs/fontes.html", "docs/metodologia.html"):
        assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in _ler(rel)


def test_security_txt_presente():
    txt = _ler("docs/.well-known/security.txt")
    assert "Contact:" in txt and "Expires:" in txt
    assert re.search(r"simples-2027-dados", txt)
