"""Limpeza dos sopros de bebida (26/11/2026).

Nos arquivos de bebida ninguém marcou o sopro na ponte: o ``prepare`` chama de
sopro todo trio de 3 amostras com PPM >= 0,6. Depois de cada sopro o PPM fica
alto por muito tempo, então muitos trios são o sensor ainda descendo do sopro
anterior, sem ninguém soprando (em ``leituras_11_alcool.csv`` a mediana da
subida do MQ-3 é negativa).

Aqui um trio ``sob_efeito`` só fica se o MQ-3 **e** a umidade sobem em relação
aos 15 s anteriores (``mq3_rise > 0`` e ``humidity_rise > 0``). A classe não
muda; só saem do treino e do teste trechos que não são sopro. As tentativas
``sem_efeito`` não passam por essa regra.

Medido deixando um arquivo de fora (``reports/limpeza_bebida.csv``): acurácia
balanceada 0,919 → 0,942, recall de bebida 0,842 → 0,888.
"""

from __future__ import annotations

import pandas as pd


def so_sopros_de_verdade(dataset: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Tira as tentativas ``sob_efeito`` em que o MQ-3 ou a umidade não subiram."""
    if dataset.empty or not {"mq3_rise", "humidity_rise", "target"} <= set(dataset.columns):
        return dataset, []
    sob = dataset["target"].astype(str) == "sob_efeito"
    subiu = (dataset["mq3_rise"] > 0) & (dataset["humidity_rise"] > 0)
    fora = sob & ~subiu
    if not fora.any():
        return dataset, []
    aviso = (
        f"{int(fora.sum())} trios de bebida sem subida de MQ-3 e umidade ficaram de fora "
        "(sensor ainda descendo do sopro anterior)"
    )
    return dataset.loc[~fora].reset_index(drop=True), [aviso]
