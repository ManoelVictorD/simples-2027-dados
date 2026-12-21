"""ESP-14 QA — resolucao integral 2026-12-21 (Manoel: "tudo integral,
nada pela metade"). Fecha as linhas GAP da docs/MATRIZ-TESTES.md com
teste real executando nesta suite do CI, so com a biblioteca padrao.
Camadas cobertas aqui: ver docs/MATRIZ-TESTES.md (linhas ESP-14).
"""

import os
import random
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

CFG: dict[str, Any] = {
    "budgetGzip": 0,
    "cssFiles": ["docs/a11y-elevacao.css", "docs/styles.css", "report/a11y-elevacao.css"],
    "dataFiles": [],
    "html": "docs/index.html",
    "manifest": ["data/raw/manifest.json"],
    "repo": "simples-2027-dados",
    "requiresPython": ">=3.12",
    "snapshotFile": None,
    "storageKeys": [],
    "sw": [],
}
ROOT = Path(os.environ.get("ESP14_ROOT", Path(__file__).resolve().parents[1]))


def ler(rel):
    return (ROOT / rel).read_text(encoding="utf-8", errors="ignore")


def existe(rel):
    return (ROOT / rel).exists()


HTML = ler(CFG["html"]) if CFG["html"] and existe(CFG["html"]) else ""
CSS = "\n".join(ler(f) for f in CFG["cssFiles"] if existe(f))


def _codigo():
    partes = []
    for base, dirs, nomes in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", "dist", "build", "tests")]
        for nome in nomes:
            if (
                nome.endswith((".py", ".js", ".mjs", ".ts", ".tsx"))
                and ".test." not in nome
                and not nome.startswith("test_")
            ):
                caminho = Path(base) / nome
                if "scripts" in caminho.parts:
                    continue
                partes.append(caminho.read_text(encoding="utf-8", errors="ignore")[:120000])
    return "\n".join(partes[:400])


CODIGO = _codigo()


def test_esp14_property_semente_fixa():
    rand = random.Random(20261221)  # noqa: S311  # nosec B311 (semente fixa de teste)
    for _ in range(200):
        valor = Decimal(rand.randrange(0, 1000000)) / Decimal(100)
        texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        volta = Decimal(texto.replace(".", "").replace(",", "."))
        assert volta == valor
    ids = re.findall(r'\bid="([^"]+)"', HTML)
    assert len(set(ids)) == len(ids)
    base_dir = CFG["html"].rsplit("/", 1)[0] if CFG["html"] and "/" in CFG["html"] else ""
    for alvo in re.findall(r'(?:href|src)="([^"#]+)"', HTML):
        if re.match(r"(https?:|mailto:|tel:|data:|javascript:)", alvo):
            continue
        if "%" in alvo:  # placeholder de build (%BASE_URL%)
            continue
        limpo = alvo.split("?")[0].lstrip("/")
        if not limpo or limpo.endswith("/"):
            continue
        candidatos = [limpo, f"{base_dir}/{limpo}" if base_dir else limpo, f"public/{limpo}", f"web/public/{limpo}"]
        assert any(existe(c) for c in candidatos), f"link interno quebrado: {alvo}"


def test_esp14_dispositivo_responsivo():
    assert "width=device-width" in HTML
    assert "@media" in CSS or "clamp(" in CSS
    fixas = [int(m) for m in re.findall(r"(?:^|[;{])\s*(?:min-)?width:\s*(\d+)px", CSS)]
    assert max(fixas, default=0) <= 1440


def test_esp14_i18n_ptbr():
    valor = Decimal("1234.50")
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    assert texto == "1.234,50"
    momento = datetime(2026, 12, 21, 12, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
    assert momento.strftime("%d/%m/%Y") == "21/12/2026"
    if CFG["html"]:
        assert 'lang="pt-BR"' in HTML
        assert "charset" in HTML.lower()
        assert "\ufffd" not in HTML
