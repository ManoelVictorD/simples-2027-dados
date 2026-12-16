"""Regressão AUD-03 (16/12/2026): tabela do simples-2027-dados estourava
28px no tablet (768px) porque a rolagem só existia até 720px."""

from pathlib import Path


def test_tabela_rolavel_no_tablet():
    css = (Path(__file__).resolve().parents[1] / "docs/styles.css").read_text(
        encoding="utf-8"
    )
    assert "@media (max-width: 900px)" in css
    assert "overflow-x: auto" in css
