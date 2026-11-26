"""Opção 2 (experimento, 26/11/2026): variações de sopros reais só no treino.

Não entra na produção. Serve para medir se mais exemplos de sopro (bebida,
conversa, enxaguante) ajudam o modelo, sem coleta nova.

Cada sopro real do treino (tentativa de 3 amostras; não as amostras avulsas de
ar parado) ganha ``copias`` variações: cada feature recebe um ruído gaussiano de
``ruido`` vezes o desvio padrão dela no treino. A classe e o arquivo são os do
original, então a validação por arquivo continua separando tudo. **O teste
nunca recebe variações**: só os arquivos reais medem o resultado.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _e_sopro(treino: pd.DataFrame) -> pd.Series:
    if "notes" not in treino.columns:
        return treino["target"].astype(str) == "sob_efeito"
    return treino["notes"].astype(str).str.contains("3 amostras") | (treino["target"].astype(str) == "sob_efeito")


def aumentar_sopros(
    treino: pd.DataFrame, colunas: list[str], copias: int = 2, ruido: float = 0.05, seed: int = 42
) -> pd.DataFrame:
    """Devolve o treino com ``copias`` variações de cada sopro real e a coluna ``sintetico``."""
    saida = treino.assign(sintetico=False)
    if copias <= 0:
        return saida
    sopros = treino[_e_sopro(treino)]
    if sopros.empty:
        return saida
    rng = np.random.default_rng(seed)
    desvio = treino[colunas].std(ddof=0).fillna(0.0).to_numpy()
    novas = []
    for k in range(copias):
        variacao = sopros.copy()
        valores = variacao[colunas].to_numpy(dtype=float)
        variacao[colunas] = valores + rng.normal(0.0, 1.0, valores.shape) * desvio * ruido
        variacao["origem"] = sopros["attempt_id"].to_numpy()
        variacao["attempt_id"] = sopros["attempt_id"].astype(str) + f"_var{k + 1}"
        variacao["sintetico"] = True
        novas.append(variacao)
    return pd.concat([saida, *novas], ignore_index=True)
