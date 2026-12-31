"""Passada ESP-08 a ESP-14 de 31/12/2026 (baseline A200).

ESP-14 (MC/DC, NPR 7150.2D): decisão crítica de aceitação em
``acerto_caixa``: aceita = recebido não negativo E a receber não
negativo E alíquota de 0 inclusive a 100 exclusive. Caso base aceito
e um par por condição recusando sozinha: 4 de 4 condições provadas
(a alíquota tem duas bordas, cada uma provada em separado).

ESP-12 (SSDF PW.5.1): padrão versionado e família S do Ruff presentes.
"""

from pathlib import Path

import pytest

from simples_2027_dados.finance import acerto_caixa

RAIZ = Path(__file__).resolve().parents[1]


def test_mcdc_caso_base_aceito() -> None:
    resultado = acerto_caixa(10_000.0, 2_000.0, 10.0)
    assert resultado["base_com_acerto"] == 12_000.0
    assert resultado["diferenca_reserva"] == 200.0


def test_mcdc_so_recebido_negativo_recusa() -> None:
    with pytest.raises(ValueError, match="receita negativa"):
        acerto_caixa(-1.0, 2_000.0, 10.0)


def test_mcdc_so_a_receber_negativo_recusa() -> None:
    with pytest.raises(ValueError, match="receita negativa"):
        acerto_caixa(10_000.0, -1.0, 10.0)


def test_mcdc_so_aliquota_abaixo_de_zero_recusa() -> None:
    with pytest.raises(ValueError, match="alíquota"):
        acerto_caixa(10_000.0, 2_000.0, -0.1)


def test_mcdc_so_aliquota_em_cem_recusa() -> None:
    with pytest.raises(ValueError, match="alíquota"):
        acerto_caixa(10_000.0, 2_000.0, 100.0)


def test_padrao_codificacao_segura_cobrado() -> None:
    padrao = (RAIZ / "docs" / "CODIFICACAO-SEGURA.md").read_text(encoding="utf-8")
    assert "PW.5.1" in padrao
    assert "validate.py" in padrao
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert '"S"' in pyproject
