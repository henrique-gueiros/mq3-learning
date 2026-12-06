"""Servidor do modelo ao vivo, no contrato da coleta (``applications/coleta/mensagens.py``)."""

import json
from pathlib import Path

import pytest

from mq3mqtt.ao_vivo import (
    ESPERA_APOS_SOPRO_S,
    FimDeSopro,
    classificar_sopro,
    fim_de_sopro,
    sessao_da_rodada,
)

RODADA = "7f1c0a52-0000-4000-8000-000000000009"


def _msg(**campos) -> bytes:
    return json.dumps(campos).encode("utf-8")


def test_fim_de_sopro_le_o_evento_da_coleta():
    fim = fim_de_sopro("mq3/placa01/eventos", _msg(rodada_id=RODADA, tipo="sopro_fim", t_ms=45000))
    assert fim == FimDeSopro(placa="placa01", rodada_id=RODADA, t_ms=45000)


@pytest.mark.parametrize(
    "topico, corpo",
    [
        ("mq3/placa01/eventos", _msg(rodada_id=RODADA, tipo="sopro_inicio", t_ms=40000)),
        ("mq3/placa01/eventos", _msg(rodada_id=RODADA, tipo="rodada_fim", t_ms=90000)),
        ("mq3/placa01/leituras", _msg(rodada_id=RODADA, tipo="sopro_fim", t_ms=45000)),
        ("outro/placa01/eventos", _msg(rodada_id=RODADA, tipo="sopro_fim", t_ms=45000)),
        ("mq3/placa01/eventos", b"nao e json"),
        ("mq3/placa01/eventos", _msg(tipo="sopro_fim", t_ms=45000)),
    ],
)
def test_o_resto_e_ignorado(topico, corpo):
    assert fim_de_sopro(topico, corpo) is None


def test_espera_a_janela_depois_do_sopro():
    from src.features import AFTER_SECONDS

    from mq3mqtt.ao_vivo import JANELA_DEPOIS_MS

    assert ESPERA_APOS_SOPRO_S > AFTER_SECONDS
    assert JANELA_DEPOIS_MS == AFTER_SECONDS * 1000


def test_sessao_da_rodada():
    assert sessao_da_rodada("leituras_3.csv", RODADA) == "leituras_3.csv"
    assert sessao_da_rodada(None, RODADA) == f"{RODADA}.csv"
    assert sessao_da_rodada("", RODADA) == f"{RODADA}.csv"


def _rodada_com_sopro(pg, com_inicio: bool = True) -> None:
    pg.execute(
        "INSERT INTO rodadas (id, placa, arquivo_sessao, origem) VALUES (%s, 'placa01', 'leituras_3.csv', 'placa')",
        (RODADA,),
    )
    for amostra in range(1, 91):
        pg.execute(
            "INSERT INTO leituras (rodada_id, amostra, t_ms, mq3_raw, humidity_pct) VALUES (%s, %s, %s, 500, 60)",
            (RODADA, amostra, amostra * 1000),
        )
    if com_inicio:
        pg.execute("INSERT INTO eventos (rodada_id, tipo, t_ms) VALUES (%s, 'sopro_inicio', 40000)", (RODADA,))
    pg.execute("INSERT INTO eventos (rodada_id, tipo, t_ms) VALUES (%s, 'sopro_fim', 45000)", (RODADA,))


@pytest.mark.integracao
def test_classifica_e_grava_o_resultado(pg):
    _rodada_com_sopro(pg)
    fim = FimDeSopro(placa="placa01", rodada_id=RODADA, t_ms=45000)

    resultado = classificar_sopro(pg, fim, Path("modelo_que_nao_existe.joblib"))

    assert resultado["rodada_id"] == RODADA
    assert resultado["sessao"] == "leituras_3.csv"
    assert resultado["status"] == "sem_modelo"
    assert resultado["prediction"] is None
    linha = pg.execute("SELECT status, attempt_id FROM resultados WHERE rodada_id = %s", (RODADA,)).fetchone()
    assert linha == ("sem_modelo", resultado["attempt_id"])


@pytest.mark.integracao
def test_sopro_fim_sem_inicio_nao_inventa_classe(pg):
    _rodada_com_sopro(pg, com_inicio=False)
    fim = FimDeSopro(placa="placa01", rodada_id=RODADA, t_ms=45000)

    resultado = classificar_sopro(pg, fim, Path("modelo_que_nao_existe.joblib"))

    assert resultado["status"] == "sem_inicio"
    assert resultado["prediction"] is None


class _Agenda:
    """Guarda os timers em vez de esperar."""

    def __init__(self):
        self.pendentes = []

    def __call__(self, atraso_s, funcao, *args):
        self.pendentes.append((atraso_s, funcao, args))

    def rodar(self):
        atual, self.pendentes = self.pendentes, []
        for _, funcao, args in atual:
            funcao(*args)


def _servidor(classificar, ultima_ms, conectar=lambda: object()):
    from mq3mqtt.ao_vivo import ServidorAoVivo

    publicados = []
    agenda = _Agenda()
    servidor = ServidorAoVivo(
        conectar=conectar,
        model_path=Path("x.joblib"),
        publicar=lambda topico, corpo: publicados.append((topico, json.loads(corpo))),
        agendar=agenda,
        classificar=classificar,
        ultima_leitura_ms=ultima_ms,
    )
    return servidor, agenda, publicados


FIM = _msg(rodada_id=RODADA, tipo="sopro_fim", t_ms=45000)


def test_sopro_fim_repetido_classifica_uma_vez():
    chamadas = []
    servidor, agenda, publicados = _servidor(
        lambda con, fim, path, aviso: chamadas.append(fim) or {"status": "sem_modelo", "prediction": None},
        lambda con, rodada_id: 80000,
    )
    servidor.ao_receber("mq3/p1/eventos", FIM)
    servidor.ao_receber("mq3/p1/eventos", FIM)
    agenda.rodar()
    assert len(chamadas) == 1
    assert publicados[0][0] == "mq3/p1/resultado"


def test_espera_as_leituras_atrasadas_e_depois_avisa():
    avisos = []
    servidor, agenda, publicados = _servidor(
        lambda con, fim, path, aviso: avisos.append(aviso) or {"status": "classificado", "prediction": "sem_efeito"},
        lambda con, rodada_id: 50000,  # janela "depois" (até 75000) nunca completa
    )
    servidor.ao_receber("mq3/p1/eventos", FIM)
    for _ in range(10):
        agenda.rodar()
    assert len(publicados) == 1
    assert avisos == ["a janela depois do sopro estava incompleta (leituras até 50.0 s)"]


def test_reconecta_quando_o_banco_cai():
    import psycopg

    conexoes = []
    tentativas = []

    def classificar(con, fim, path, aviso):
        tentativas.append(con)
        if len(tentativas) == 1:
            raise psycopg.OperationalError("caiu")
        return {"status": "sem_modelo", "prediction": None}

    servidor, agenda, publicados = _servidor(
        classificar, lambda con, rodada_id: 80000, conectar=lambda: conexoes.append(object()) or conexoes[-1]
    )
    servidor.ao_receber("mq3/p1/eventos", FIM)
    agenda.rodar()
    assert len(publicados) == 1
    assert tentativas[0] is not tentativas[1]


def test_connect_with_retry_insiste_ate_o_banco_subir(monkeypatch):
    import psycopg

    from mq3mqtt import config

    tentativas = []

    def conectar(url, autocommit):
        tentativas.append(url)
        if len(tentativas) < 50:
            raise psycopg.OperationalError("ainda subindo")
        return "conexao"

    monkeypatch.setattr(psycopg, "connect", conectar)
    assert config.connect_with_retry("postgresql://x", attempts=0, pause_s=0) == "conexao"
    assert len(tentativas) == 50


# ---- placa sem marcação: o servidor detecta o sopro e o modelo classifica cada um ----


def _leitura(t_ms, umid=72.0, mq3=1000, rodada=RODADA):
    return _msg(rodada_id=rodada, amostra=t_ms // 1000, t_ms=t_ms, mq3_raw=mq3, humidity_pct=umid)


def _publicar(servidor, inicio_s, umidades, rodada=RODADA, placa="p1"):
    for i, umid in enumerate(umidades):
        servidor.ao_receber(f"mq3/{placa}/leituras", _leitura((inicio_s + i) * 1000, umid, rodada=rodada))


def _servidor_detectando(predicao="sem_efeito"):
    sopros = []

    def classificar(con, fim, path, aviso):
        sopros.append(fim)
        return {"rodada_id": fim.rodada_id, "t_ms": fim.t_ms, "status": "classificado", "prediction": predicao}

    servidor, agenda, publicados = _servidor(classificar, lambda con, rodada_id: 10**9)
    return servidor, agenda, publicados, sopros


def test_sopro_detectado_pela_umidade_e_classificado_uma_vez():
    from mq3mqtt.ao_vivo import SOPRO_DETECTADO_MS

    servidor, agenda, publicados, sopros = _servidor_detectando()
    _publicar(servidor, 0, [74.0] * 30 + [80.0, 82.0, 82.0, 81.0] + [80.0 - 0.3 * s for s in range(30)])
    agenda.rodar()
    assert len(sopros) == 1
    assert sopros[0].inicio_ms == 30_000  # primeira leitura acima do ar de antes
    assert sopros[0].t_ms == 30_000 + SOPRO_DETECTADO_MS
    assert publicados[0][1]["origem"] == "detectado"


def test_ar_parado_nao_gera_classificacao():
    servidor, agenda, publicados, sopros = _servidor_detectando()
    _publicar(servidor, 0, [72.0 + (s % 2) for s in range(120)])
    agenda.rodar()
    assert sopros == []


def test_sopro_detectado_sob_efeito_alerta_direto():
    servidor, agenda, publicados, _ = _servidor_detectando("sob_efeito")
    _publicar(servidor, 0, [60.0] * 30 + [70.0] * 4)
    agenda.rodar()
    assert publicados[0][1]["alerta"] is True


def test_cada_rodada_tem_o_proprio_detector():
    outra = "7f1c0a52-0000-4000-8000-00000000000a"
    servidor, agenda, publicados, sopros = _servidor_detectando()
    _publicar(servidor, 0, [60.0] * 30, rodada=RODADA)
    _publicar(servidor, 0, [60.0] * 30 + [70.0] * 4, rodada=outra, placa="p2")
    agenda.rodar()
    assert [s.rodada_id for s in sopros] == [outra]


def test_sopro_detectado_e_descartado_se_a_rodada_for_marcada_antes_de_classificar():
    """O ``sopro_inicio`` pode chegar depois das leituras (tópicos diferentes)."""
    servidor, agenda, publicados, sopros = _servidor_detectando()
    _publicar(servidor, 0, [60.0] * 30 + [70.0] * 4)
    servidor.ao_receber("mq3/p1/eventos", _msg(rodada_id=RODADA, tipo="sopro_inicio", t_ms=31000))
    agenda.rodar()
    assert sopros == []
    assert publicados == []


def test_rodada_marcada_na_ponte_nao_usa_a_deteccao():
    servidor, agenda, publicados, sopros = _servidor_detectando()
    servidor.ao_receber("mq3/p1/eventos", _msg(rodada_id=RODADA, tipo="sopro_inicio", t_ms=1000))
    _publicar(servidor, 0, [60.0] * 30 + [70.0] * 4)
    agenda.rodar()
    assert sopros == []


def test_sopro_marcado_alerta_direto():
    servidor, agenda, publicados = _servidor(
        lambda con, fim, path, aviso: {"status": "classificado", "prediction": "sob_efeito"},
        lambda con, rodada_id: 10**9,
    )
    servidor.ao_receber("mq3/p1/eventos", FIM)
    agenda.rodar()
    assert publicados[0][1]["origem"] == "marcado"
    assert publicados[0][1]["alerta"] is True


@pytest.mark.integracao
def test_classifica_janela_com_inicio_conhecido_sem_evento_no_banco(pg):
    _rodada_com_sopro(pg, com_inicio=False)
    fim = FimDeSopro(placa="placa01", rodada_id=RODADA, t_ms=42000, inicio_ms=40000)

    resultado = classificar_sopro(pg, fim, Path("modelo_que_nao_existe.joblib"))

    assert resultado["status"] == "sem_modelo"  # usou o início dado, não "sem_inicio"
