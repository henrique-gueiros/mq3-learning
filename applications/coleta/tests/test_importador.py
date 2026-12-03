from pathlib import Path

import pytest

from coleta.importador import importar, ler_csv_sessao, sopros_do_attempts
from coleta.serial_proto import CABECALHO_CSV

REPO = Path(__file__).resolve().parents[3]
CABECALHO_ATTEMPTS = "attempt_id,session_file,participant_id,condition,blow_start_s,blow_end_s,reference_mg_l,notes\n"


def _sessao(pasta: Path, nome: str = "s.csv") -> Path:
    caminho = pasta / nome
    caminho.write_text(CABECALHO_CSV + "1,1000,1200,0.4,450,520,,,0\n2,21000,1600,0.4,600,530,30.0,60.0,0\n")
    return caminho


def _attempts(pasta: Path, *linhas: str) -> Path:
    caminho = pasta / "attempts.csv"
    caminho.write_text(CABECALHO_ATTEMPTS + "".join(linha + "\n" for linha in linhas))
    return caminho


def test_le_amostra_real():
    leituras = ler_csv_sessao(REPO / "ml" / "data" / "placa" / "leituras.csv")
    assert leituras and leituras[0].amostra == 38


def test_linha_invalida_diz_onde(tmp_path):
    caminho = tmp_path / "s.csv"
    caminho.write_text(CABECALHO_CSV + "1,1000,1200,0.4,450,520,,,0\n2,abc\n")
    with pytest.raises(ValueError, match="linha 3"):
        ler_csv_sessao(caminho)


def test_cabecalho_errado(tmp_path):
    caminho = tmp_path / "s.csv"
    caminho.write_text("a,b\n1,2\n")
    with pytest.raises(ValueError, match="cabeçalho"):
        ler_csv_sessao(caminho)


def test_sopros_do_attempts(tmp_path):
    attempts = _attempts(
        tmp_path,
        "a1,s.csv,p01,perfume,20.4,25.5,,",
        "a2,s.csv,p01,perfume,80,,,",
        "a3,outro.csv,p01,clean,10,,,",
    )
    assert sopros_do_attempts(attempts, "s.csv") == ({"perfume"}, [(20400, 25500), (80000, None)])
    assert sopros_do_attempts(tmp_path / "nao_existe.csv", "s.csv") == (set(), [])


@pytest.mark.integracao
def test_importa_sopros_como_eventos(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,perfume,20,,,")
    importar(pg, _sessao(tmp_path), "perfume", "p01", "placa01", attempts)
    assert pg.execute("select inicio_ms, origem from v_sopros").fetchall() == [(20000, "importador")]
    assert pg.execute("select count(*) from leituras").fetchone() == (2,)


@pytest.mark.integracao
def test_importar_duas_vezes_recusa(pg, tmp_path):
    sessao = _sessao(tmp_path)
    attempts = tmp_path / "vazio.csv"
    importar(pg, sessao, "perfume", "p01", "placa01", attempts)
    with pytest.raises(ValueError, match="já importado"):
        importar(pg, sessao, "perfume", "p01", "placa01", attempts)


@pytest.mark.integracao
def test_condicoes_misturadas_recusa(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,perfume,20,,,", "a2,s.csv,p01,clean,80,,,")
    with pytest.raises(ValueError, match="clean"):
        importar(pg, _sessao(tmp_path), "perfume", "p01", "placa01", attempts)
    assert pg.execute("select count(*) from rodadas").fetchone() == (0,)


@pytest.mark.integracao
def test_caso_divergente_do_attempts_recusa(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,clean,20,,,")
    with pytest.raises(ValueError):
        importar(pg, _sessao(tmp_path), "perfume", "p01", "placa01", attempts)


def test_caso_desconhecido_recusa(tmp_path):
    with pytest.raises(ValueError, match="caso desconhecido"):
        importar(None, _sessao(tmp_path), "vodka", "p01", "placa01", tmp_path / "a.csv")


def test_le_csv_no_formato_com_rs(tmp_path):
    caminho = tmp_path / "s.csv"
    caminho.write_text(
        "amostra,t_ms,mq3_raw,ppm,rs,rs_rsar,mq135_raw,mq135_mv,temperature_c,humidity_pct,alcool,tensao_atual_mv,tensao_referencia_mv\n"
        "1,1002,922,0.4,4.61,1.01,202,294,,,0,892.00,901.70\n"
    )
    leituras = ler_csv_sessao(caminho)
    assert [(l.amostra, l.mq3_raw, l.mq135_raw, l.temperature_c) for l in leituras] == [(1, 922, 202, None)]


def test_le_csv_no_formato_de_11_colunas(tmp_path):
    caminho = tmp_path / "s.csv"
    caminho.write_text(
        "amostra,t_ms,mq3_raw,ppm,rs,rs_rsar,mq135_raw,mq135_mv,temperature_c,humidity_pct,alcool\n"
        "1,1002,922,0.4,4.61,1.01,202,294,29.1,48.1,0\n"
    )
    leituras = ler_csv_sessao(caminho)
    assert [(l.mq3_raw, l.humidity_pct) for l in leituras] == [(922, 48.1)]


@pytest.mark.integracao
def test_sopro_sem_alcool_tem_caso_proprio_na_tela(pg, tmp_path):
    """No attempts.csv a condição continua clean (rótulo de ML); na tela o caso é clean_breath."""
    attempts = _attempts(tmp_path, "a1,s.csv,p01,clean,20,,,")
    importar(pg, _sessao(tmp_path), "clean_breath", "p01", "placa01", attempts)
    assert pg.execute("select caso from rodadas").fetchone() == ("clean_breath",)


@pytest.mark.integracao
def test_sopro_sem_alcool_aceita_rotulo_sem_efeito(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,sem_efeito,20,,,")
    importar(pg, _sessao(tmp_path), "clean_breath", "p01", "placa01", attempts)
    assert pg.execute("select caso from rodadas").fetchone() == ("clean_breath",)


@pytest.mark.integracao
def test_sopro_sem_alcool_recusa_bebida(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,drink,20,,,")
    with pytest.raises(ValueError):
        importar(pg, _sessao(tmp_path), "clean_breath", "p01", "placa01", attempts)


def test_caso_da_tela_nao_vale_fora_do_importador():
    from coleta.casos import validar_caso

    with pytest.raises(ValueError, match="caso desconhecido"):
        validar_caso("clean_breath")


@pytest.mark.integracao
def test_aceita_attempts_ja_em_duas_classes(pg, tmp_path):
    """Depois do ``prepare`` o attempts.csv só tem sem_efeito/sob_efeito; o lote precisa reimportar."""
    attempts = _attempts(tmp_path, "a1,s.csv,p01,sob_efeito,20,,,")
    importar(pg, _sessao(tmp_path), "drink", "p01", "placa01", attempts)
    assert pg.execute("select caso from rodadas").fetchone() == ("drink",)


@pytest.mark.integracao
def test_classe_que_nao_bate_com_o_caso_recusa(pg, tmp_path):
    attempts = _attempts(tmp_path, "a1,s.csv,p01,sob_efeito,20,,,")
    with pytest.raises(ValueError):
        importar(pg, _sessao(tmp_path), "perfume", "p01", "placa01", attempts)


def test_amostras_avulsas_e_trios_de_umidade_nao_viram_sopro(tmp_path):
    """O prepare põe no attempts.csv cada amostra de ambiente; isso não é sopro."""
    attempts = _attempts(
        tmp_path,
        "a1,s.csv,equipe,sem_efeito,0.9,0.91,,uma amostra; umidade abaixo de 60% ou vazia; arquivo sem alcool",
        "a2,s.csv,equipe,sem_efeito,5,8,,3 amostras seguidas com umidade >= 60%; hipotese para marcar sopro em arquivo sem alcool",
        "a3,s.csv,p01,sem_efeito,24,31,,sopro sem alcool; marcado depois da coleta",
    )
    assert sopros_do_attempts(attempts, "s.csv") == ({"sem_efeito"}, [(24000, 31000)])


def test_sopros_de_bebida_pelo_nome_original_do_arquivo(tmp_path):
    """Os trios de bebida ficam no attempts.csv com o nome da placa (leituras_11_alcool.csv)."""
    attempts = _attempts(
        tmp_path,
        'b1,leituras_11_alcool.csv,equipe,sob_efeito,74.345,76.665,,"3 amostras seguidas; trio de fora se algum ppm < 0,6"',
    )
    assert sopros_do_attempts(attempts, "2026-11-12_equipe_drink_1.csv") == (set(), [])
    assert sopros_do_attempts(attempts, "2026-11-12_equipe_drink_1.csv", outros_nomes=("leituras_11_alcool.csv",)) == (
        {"sob_efeito"},
        [(74345, 76665)],
    )


@pytest.mark.integracao
def test_reimportar_atualiza_os_sopros_sem_duplicar_leituras(pg, tmp_path):
    """Um banco importado com a regra antiga (amostras de ambiente como sopro) se corrige ao repetir."""
    sessao = _sessao(tmp_path)
    antigo = _attempts(tmp_path, "a1,s.csv,p01,clean,1,,,", "a2,s.csv,p01,clean,2,,,")
    importar(pg, sessao, "clean", "p01", "placa01", antigo)
    novo = _attempts(tmp_path, "a1,s.csv,p01,sem_efeito,0.9,0.91,,uma amostra; arquivo sem alcool")
    with pytest.raises(ValueError, match="já importado"):
        importar(pg, sessao, "clean", "p01", "placa01", novo)
    assert pg.execute("select count(*) from eventos where tipo like 'sopro%'").fetchone() == (0,)
    assert pg.execute("select count(*) from leituras").fetchone() == (2,)
