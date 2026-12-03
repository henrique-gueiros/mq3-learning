"""Extrai do banco os trechos REAIS que o streaming de teste da tela repete.

Uso (de dentro de ``applications/``)::

    python -m coleta.trechos_demo

Grava ``frontend/src/aovivo/trechosReais.json``. As leituras saem do banco como
foram coletadas (sem edição); os horários de cada trecho são os de uma tentativa
do ``ml/data/raw/attempts.csv``. Os três arquivos são do grupo de TESTE do
``ml/config/split.json``: o modelo não treinou com eles.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import psycopg

from coleta.config import Config

SAIDA = Path(__file__).resolve().parents[1] / "frontend" / "src" / "aovivo" / "trechosReais.json"
ANTES_S = 15.0
DEPOIS_S = 30.0

# rótulo, sessão no banco, tentativa do attempts.csv e o trecho classificado (s)
TRECHOS: List[Dict[str, Any]] = [
    {
        "rotulo": "sem_alcool",
        "sessao": "2026-11-27_p03_sopro_sem_alcool_1.csv",
        "attempt_id": "2026-11-27_p03_sopro_sem_alcool_1_s1",
        "inicio_s": 25.755,
        "fim_s": 35.11,
        "sopro": True,
    },
    {
        # o perfume não tem sopro: no attempts.csv cada leitura é uma tentativa;
        # aqui vão as tentativas s11 a s15 juntas (cerca de 5 s)
        "rotulo": "perfume",
        "sessao": "2026-11-12_equipe_perfume_1.csv",
        "attempt_id": "2026-11-12_equipe_perfume_1_s11..s15",
        "inicio_s": 15.596,
        "fim_s": 20.867,
        "sopro": False,
    },
    {
        # leituras_14_Alcool3.csv no attempts.csv (applications/dados/lote-2026-11.csv)
        "rotulo": "com_alcool",
        "sessao": "2026-11-12_equipe_drink_3.csv",
        "attempt_id": "leituras_14_Alcool3_s14",
        "inicio_s": 65.325,
        "fim_s": 68.427,
        "sopro": True,
    },
]

CONSULTA = """
SELECT l.tempo_s, l.mq3_raw, l.mq135_raw, l.temperature_c, l.humidity_pct, l.ppm
FROM v_leituras l JOIN rodadas r ON r.id = l.rodada_id
WHERE r.arquivo_sessao = %s AND l.tempo_s BETWEEN %s AND %s
ORDER BY l.tempo_s
"""


def extrair(con) -> List[Dict[str, Any]]:
    """Os trechos com as leituras de 15 s antes a 30 s depois de cada um."""
    saida = []
    for t in TRECHOS:
        linhas = con.execute(CONSULTA, (t["sessao"], t["inicio_s"] - ANTES_S, t["fim_s"] + DEPOIS_S)).fetchall()
        if not linhas:
            raise ValueError(f"{t['sessao']} não tem leituras no banco")
        campos = ("t_s", "mq3_raw", "mq135_raw", "temperature_c", "humidity_pct", "ppm")
        saida.append({**t, "leituras": [dict(zip(campos, linha)) for linha in linhas]})
    return saida


def main() -> None:
    """Lê o banco e grava o JSON da tela."""
    with psycopg.connect(Config.do_ambiente().pg_dsn) as con:
        trechos = extrair(con)
    SAIDA.write_text(json.dumps(trechos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{SAIDA}: " + ", ".join(f"{t['rotulo']} {len(t['leituras'])} leituras" for t in trechos))


if __name__ == "__main__":
    main()
