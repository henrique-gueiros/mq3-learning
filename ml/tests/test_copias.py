"""Leituras copiadas: a mesma leitura repetida no fim do arquivo não conta duas vezes."""

import pandas as pd

from src.copias import sem_leituras_repetidas


def _sessao(valores):
    return pd.DataFrame(
        {
            "amostra": range(1, len(valores) + 1),
            "t_ms": [1000 * (i + 1) for i in range(len(valores))],
            "mq3_raw": [v[0] for v in valores],
            "humidity_pct": [v[1] for v in valores],
        }
    )


def test_copias_saem_e_os_originais_ficam():
    originais = [(800, 50.0), (900, 60.0), (1200, 80.0)]
    sessao = _sessao(originais + originais + originais)  # laço copiado duas vezes
    limpa = sem_leituras_repetidas(sessao)
    assert limpa["t_ms"].tolist() == [1000, 2000, 3000]


def test_leituras_reais_diferentes_nao_saem():
    sessao = _sessao([(800, 50.0), (801, 50.0), (800, 50.1)])
    assert len(sem_leituras_repetidas(sessao)) == 3


def test_ignora_amostra_e_tempo_ao_comparar():
    sessao = _sessao([(800, 50.0), (900, 60.0)])
    sessao.loc[len(sessao)] = [99, 99000, 800, 50.0]
    assert len(sem_leituras_repetidas(sessao)) == 2
