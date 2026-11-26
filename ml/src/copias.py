"""Leituras repetidas: o laço copiado no fim de um CSV conta uma vez só.

Os quatro ``leituras_*alcool*.csv`` receberam cópias das próprias leituras no
fim do arquivo (commit ``9b49aaf``), com ``amostra`` e ``t_ms`` novos. Elas não
trazem informação nova e, numa validação, uma cópia de um sopro do treino
passa como acerto no teste. Aqui a leitura que repete **todos** os valores
dos sensores de uma leitura anterior do mesmo arquivo sai; a primeira fica.

Leituras reais quase nunca repetem todos os valores de uma vez. Nos arquivos
de ambiente, a repetição exata é rara (44 em 7.784 no maior), e tirar essas
poucas linhas não muda o recorte.
"""

from __future__ import annotations

import pandas as pd

# Colunas que identificam o momento, não a leitura: ficam de fora da comparação.
_TEMPO = ("amostra", "t_ms", "session_file")


def sem_leituras_repetidas(sessao: pd.DataFrame) -> pd.DataFrame:
    """Tira as linhas que repetem todos os valores de sensor de uma linha anterior."""
    valores = [c for c in sessao.columns if c not in _TEMPO]
    if not valores:
        return sessao
    return sessao.loc[~sessao.duplicated(subset=valores, keep="first")]
