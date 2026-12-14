#!/usr/bin/env python3
"""Reconstrói o dataset inteiro (1 comando): python scripts/build_dataset.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simples_2027_dados.build import build

if __name__ == "__main__":
    m = build()
    a = m["agregados"]
    print(f"OK: {a['linhas_das']} linhas de DAS "
          f"({a['linhas_confirmadas']} confirmadas, "
          f"{a['linhas_modeladas']} modeladas), "
          f"{a['eventos_calendario']} eventos, "
          f"{a['cenarios_simulacao']} cenários")
