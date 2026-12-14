"""Cálculos do DAS do MEI e do acerto do regime de caixa.

DAS do MEI = INSS (percentual do salário mínimo) + parcelas fixas
(ICMS, ISS, CBS, IBS). A parcela do INSS é fórmula: o salário mínimo
de 2027 não estava oficializado na coleta, então nenhum total de
2027 em diante é congelado como fato — quem usa informa o salário
mínimo e o total sai da fórmula.

Acerto de caixa (art. 144-C da Resolução CGSN 140/2018, incluído pela
Resolução CGSN 196/2026): ME/EPP no regime de caixa em 2026 soma à
base de dezembro tudo que vendeu/prestou e não recebeu em 31/12/2026,
inclusive parcela não vencida. A simulação aplica uma alíquota
efetiva informada sobre a base com e sem o acerto — é estimativa de
reserva, não apuração: a alíquota real depende da RBT12 e do anexo.
"""
from __future__ import annotations


def das_mei(salario_minimo: float, inss_pct: float, icms: float,
            iss: float, cbs: float, ibs: float) -> dict:
    if salario_minimo < 0:
        raise ValueError("salário mínimo negativo")
    if not 0 <= inss_pct <= 100:
        raise ValueError("percentual do INSS fora de [0, 100]")
    for nome, valor in (("icms", icms), ("iss", iss),
                        ("cbs", cbs), ("ibs", ibs)):
        if valor < 0:
            raise ValueError(f"parcela fixa negativa: {nome}")
    inss = salario_minimo * inss_pct / 100
    fixos = icms + iss + cbs + ibs
    return {
        "inss": round(inss, 2),
        "fixos_consumo": round(fixos, 3),
        "total_mensal": round(inss + fixos, 2),
        "total_anual": round((inss + fixos) * 12, 2),
    }


def acerto_caixa(recebido_dezembro: float, a_receber_31_12: float,
                 aliquota_efetiva_pct: float) -> dict:
    """DAS de dezembro com e sem o acerto do art. 144-C."""
    if recebido_dezembro < 0 or a_receber_31_12 < 0:
        raise ValueError("receita negativa")
    if not 0 <= aliquota_efetiva_pct < 100:
        raise ValueError("alíquota efetiva fora de [0, 100)")
    aliq = aliquota_efetiva_pct / 100
    base_sem = recebido_dezembro
    base_com = recebido_dezembro + a_receber_31_12
    das_sem = base_sem * aliq
    das_com = base_com * aliq
    return {
        "base_sem_acerto": round(base_sem, 2),
        "base_com_acerto": round(base_com, 2),
        "das_sem_acerto": round(das_sem, 2),
        "das_com_acerto": round(das_com, 2),
        "diferenca_reserva": round(das_com - das_sem, 2),
        "multiplo": (round(das_com / das_sem, 3) if das_sem > 0 else None),
        "pct_a_receber_na_base": (
            round(a_receber_31_12 / base_com * 100, 2) if base_com > 0
            else 0.0),
    }


def reserva_mensal(diferenca: float, meses: int) -> float:
    """Quanto guardar por mês até 20/01/2027 para cobrir o acerto."""
    if diferenca < 0:
        raise ValueError("diferença negativa")
    if meses < 1:
        raise ValueError("meses deve ser >= 1")
    return round(diferenca / meses, 2)
