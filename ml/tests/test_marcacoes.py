"""Marcações feitas na ponte (Enter e f) ou à mão não são apagadas pela preparação."""

from __future__ import annotations

import pandas as pd

from src.paths import ProjectPaths

CABECALHO = "attempt_id,session_file,participant_id,condition,blow_start_s,blow_end_s,reference_mg_l,notes\n"


def _pasta(tmp_path):
    paths = ProjectPaths(tmp_path)
    paths.raw_sessions_dir.mkdir(parents=True)
    # um arquivo de álcool faz a preparação reescrever as tentativas
    pd.DataFrame({"t_ms": [1000, 2000, 3000], "ppm": [0.8, 0.9, 0.9], "humidity_pct": [70, 75, 80]}).to_csv(
        paths.raw_sessions_dir / "leituras_11_alcool.csv", index=False
    )
    quadro = pd.DataFrame({"t_ms": [1000 * i for i in range(1, 40)], "humidity_pct": [45] * 39})
    quadro.to_csv(paths.raw_sessions_dir / "2026-11-27_p02_sopro_sem_alcool_1.csv", index=False)
    quadro.to_csv(paths.raw_sessions_dir / "leituras_ambiente.csv", index=False)
    return paths


def test_sessao_marcada_na_ponte_mantem_os_sopros(tmp_path):
    from src.amostras_sem_efeito import reorganizar_amostras_sem_efeito

    paths = _pasta(tmp_path)
    paths.raw_attempts.write_text(
        CABECALHO
        + "2026-11-27_p02_sopro_sem_alcool_1_s1,2026-11-27_p02_sopro_sem_alcool_1.csv,p02,clean,24.855,34.562,,sopro sem alcool; marcado ao vivo\n",
        encoding="utf-8",
    )

    reorganizar_amostras_sem_efeito(paths)
    tentativas = pd.read_csv(paths.raw_attempts)

    marcada = tentativas[tentativas["session_file"] == "2026-11-27_p02_sopro_sem_alcool_1.csv"]
    assert marcada["attempt_id"].tolist() == ["2026-11-27_p02_sopro_sem_alcool_1_s1"]
    assert marcada["blow_start_s"].tolist() == [24.855]
    # a sessão sem marcação continua ganhando as tentativas automáticas
    assert (tentativas["session_file"] == "leituras_ambiente.csv").sum() > 0


def test_ponte_sem_observacao_tambem_e_marcacao(tmp_path):
    from src.marcacoes import sessoes_marcadas

    paths = _pasta(tmp_path)
    paths.raw_attempts.write_text(
        CABECALHO
        + "x_s1,2026-11-27_p02_sopro_sem_alcool_1.csv,p02,clean,24.8,34.5,,\n"
        + "y_s1,leituras_ambiente.csv,equipe,sem_efeito,1,1.001,,uma amostra; umidade abaixo de 60% ou vazia; arquivo sem alcool\n",
        encoding="utf-8",
    )
    assert sessoes_marcadas(paths.raw_attempts) == {"2026-11-27_p02_sopro_sem_alcool_1.csv"}


def test_bebida_marcada_na_ponte_nao_vira_trio_de_ppm(tmp_path):
    from src.sopros_bebida import reorganizar_sopros_de_bebida

    paths = _pasta(tmp_path)
    paths.raw_attempts.write_text(
        CABECALHO + "b_s1,leituras_11_alcool.csv,p05,drink,1.0,2.5,,\n",
        encoding="utf-8",
    )
    reorganizar_sopros_de_bebida(paths)
    tentativas = pd.read_csv(paths.raw_attempts)
    assert tentativas[tentativas["session_file"] == "leituras_11_alcool.csv"]["attempt_id"].tolist() == ["b_s1"]


def test_sopro_sem_alcool_marcado_continua_sem_efeito_depois_da_preparacao(tmp_path):
    from src.amostras_sem_efeito import deixar_so_duas_classes, reorganizar_amostras_sem_efeito
    from src.sopros_bebida import reorganizar_sopros_de_bebida

    paths = _pasta(tmp_path)
    paths.raw_attempts.write_text(
        CABECALHO + "p_s1,2026-11-27_p02_sopro_sem_alcool_1.csv,p02,clean,24.8,34.5,,\n",
        encoding="utf-8",
    )
    reorganizar_sopros_de_bebida(paths)
    reorganizar_amostras_sem_efeito(paths)
    deixar_so_duas_classes(paths.raw_attempts)
    tentativas = pd.read_csv(paths.raw_attempts)
    marcada = tentativas[tentativas["session_file"] == "2026-11-27_p02_sopro_sem_alcool_1.csv"]
    assert marcada["attempt_id"].tolist() == ["p_s1"]
    assert marcada["condition"].tolist() == ["sem_efeito"]
