"""Marcações de sopro feitas por pessoas: a preparação não as apaga.

A ponte grava cada sopro marcado com Enter e ``f`` no ``attempts.csv``, com a
observação vazia; marcações escritas depois da coleta trazem uma observação da
equipe. As tentativas que a preparação cria sozinha (por PPM ou por umidade)
têm sempre uma destas observações. Uma sessão com qualquer tentativa que não
seja dessas é tratada como **marcada**: a preparação mantém as tentativas dela
como estão e não cria outras.
"""

from __future__ import annotations

import csv
from pathlib import Path

# Começo das observações que a própria preparação escreve.
# Curtos de propósito: a observação dos trios de PPM tem uma vírgula ("ppm < 0,6")
# e, numa linha sem aspas, chega cortada.
NOTAS_DA_PREPARACAO = (
    "3 amostras seguidas",
    "uma amostra;",
)


def gerada_pela_preparacao(nota: str) -> bool:
    """Verdadeiro se a observação é uma das que a preparação escreve."""
    nota = (nota or "").strip()
    return any(nota.startswith(inicio) for inicio in NOTAS_DA_PREPARACAO)


def sessoes_marcadas(attempts: Path) -> set[str]:
    """Sessões com pelo menos uma tentativa que a preparação não criou."""
    attempts = Path(attempts)
    if not attempts.exists() or attempts.stat().st_size == 0:
        return set()
    marcadas: set[str] = set()
    with attempts.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            sessao = (linha.get("session_file") or "").strip()
            if sessao and not gerada_pela_preparacao(linha.get("notes", "")):
                marcadas.add(sessao if sessao.lower().endswith(".csv") else f"{sessao}.csv")
    return marcadas
