"""Limpeza dos sopros de bebida: o trio só conta se o MQ-3 e a umidade sobem."""

import pandas as pd

from src.limpeza_sopros import so_sopros_de_verdade


def test_bebida_sem_subida_sai_e_sem_efeito_fica():
    dataset = pd.DataFrame(
        {
            "attempt_id": ["b1", "b2", "b3", "s1"],
            "target": ["sob_efeito", "sob_efeito", "sob_efeito", "sem_efeito"],
            "mq3_rise": [300.0, -55.0, 120.0, -10.0],
            "humidity_rise": [6.0, 4.0, 0.0, -1.0],
        }
    )
    limpo, avisos = so_sopros_de_verdade(dataset)
    assert limpo["attempt_id"].tolist() == ["b1", "s1"]
    assert any("2" in aviso for aviso in avisos)
