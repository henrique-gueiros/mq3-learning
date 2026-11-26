"""Opção 2 (experimento): variações de sopros reais só no treino."""

import numpy as np
import pandas as pd

from src.aumento import aumentar_sopros


def _treino():
    return pd.DataFrame(
        {
            "attempt_id": ["a1", "a2", "b1", "c1"],
            "session_file": ["drink.csv", "drink.csv", "ambiente.csv", "conversa.csv"],
            "target": ["sob_efeito", "sob_efeito", "sem_efeito", "sem_efeito"],
            "notes": ["3 amostras", "3 amostras", "uma amostra", "3 amostras com umidade >= 60%"],
            "mq3_rise": [300.0, 280.0, 5.0, 80.0],
            "humidity_peak": [90.0, 88.0, 40.0, 70.0],
        }
    )


def test_cria_variacoes_so_dos_sopros_e_mantem_os_originais():
    treino = _treino()
    aumentado = aumentar_sopros(treino, ["mq3_rise", "humidity_peak"], copias=2, ruido=0.05, seed=1)
    originais = aumentado[~aumentado["sintetico"]]
    assert len(originais) == len(treino)
    sinteticos = aumentado[aumentado["sintetico"]]
    # 3 sopros (2 bebidas e a conversa) x 2 variações; a amostra avulsa de ambiente não ganha variação
    assert len(sinteticos) == 6
    assert set(sinteticos["session_file"]) == {"drink.csv", "conversa.csv"}


def test_variacao_fica_perto_do_original_e_com_a_mesma_classe():
    treino = _treino()
    aumentado = aumentar_sopros(treino, ["mq3_rise", "humidity_peak"], copias=3, ruido=0.05, seed=1)
    for _, linha in aumentado[aumentado["sintetico"]].iterrows():
        origem = treino[treino["attempt_id"] == linha["origem"]].iloc[0]
        assert linha["target"] == origem["target"]
        assert abs(linha["mq3_rise"] - origem["mq3_rise"]) < 0.5 * treino["mq3_rise"].std()


def test_sem_copias_nao_muda_nada():
    treino = _treino()
    assert aumentar_sopros(treino, ["mq3_rise"], copias=0).drop(columns="sintetico").equals(treino)
