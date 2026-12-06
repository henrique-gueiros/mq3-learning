"""Detecção do sopro pelas subidas sobre o ar de pouco antes (placa sem marcação)."""

from mq3mqtt.deteccao import REFRATARIO_MS, SUBIDA_UMIDADE, DetectorDeSopro, Leitura


def _serie(detector, inicio_s, valores_umid, mq3=1000):
    """Uma leitura por segundo a partir de ``inicio_s``; devolve os inícios de sopro achados."""
    achados = []
    for i, umid in enumerate(valores_umid):
        valor_mq3 = mq3[i] if isinstance(mq3, list) else mq3
        achado = detector.receber(Leitura(t_ms=(inicio_s + i) * 1000, umid=umid, mq3=valor_mq3))
        if achado is not None:
            achados.append(achado)
    return achados


def _ambiente(detector, inicio_s, segundos, umid=72.0):
    """Ar parado com ruído de 1 ponto (resolução do DHT11)."""
    return _serie(detector, inicio_s, [umid + (s % 2) for s in range(segundos)])


def test_ambiente_parado_com_ruido_nao_vira_sopro():
    d = DetectorDeSopro()
    assert _ambiente(d, 0, 300) == []


def test_sopro_em_ambiente_umido_e_detectado_pela_subida_e_nao_pelo_valor():
    d = DetectorDeSopro()
    _ambiente(d, 0, 30, umid=74.0)
    achados = _serie(d, 30, [74.0 + SUBIDA_UMIDADE + 2] * 5)
    assert achados == [30_000]  # início = a primeira leitura acima, como os trios do treino


def test_so_gas_sem_umidade_nao_e_sopro():
    """Perfume ou álcool no ar sobem o MQ-3 sem umedecer o ar: não é sopro (a tela faz igual)."""
    d = DetectorDeSopro()
    _ambiente(d, 0, 30)
    assert _serie(d, 30, [72.0] * 20, mq3=2400) == []


def test_subida_de_3_pontos_em_ambiente_umido_ja_e_sopro():
    d = DetectorDeSopro()
    _ambiente(d, 0, 30, umid=78.0)
    assert len(_serie(d, 30, [78.0 + SUBIDA_UMIDADE] * 3)) == 1  # mínima 78%: subida de 3 pontos


def test_ruido_do_mq3_em_ar_parado_nao_vira_sopro():
    d = DetectorDeSopro()
    ruido = [1000 + (120 if s % 3 == 0 else -120 if s % 3 == 1 else 0) for s in range(200)]
    assert _serie(d, 0, [72.0] * 200, mq3=ruido) == []


def test_uma_leitura_isolada_acima_nao_basta():
    d = DetectorDeSopro()
    _ambiente(d, 0, 30)
    assert _serie(d, 30, [90.0]) == []
    assert _ambiente(d, 31, 30) == []


def test_nao_detecta_antes_de_ter_o_ar_de_antes():
    d = DetectorDeSopro()
    _ambiente(d, 0, 5)
    assert _serie(d, 5, [90.0] * 5, mq3=2000) == []


def test_um_sopro_que_sobe_e_desce_devagar_vira_uma_deteccao_so():
    d = DetectorDeSopro()
    _ambiente(d, 0, 30, umid=47.0)
    subida = [52.0, 68.0, 72.0, 72.0, 71.0]
    descida = [71.0 - 0.5 * s for s in range(40)]  # volta devagar, como no DHT11
    assert len(_serie(d, 30, subida + descida)) == 1


def test_segundo_sopro_com_a_umidade_ainda_alta_do_primeiro_e_detectado():
    """Como p03 em 27/11: o 2º sopro começa com a umidade ainda em ~75%."""
    d = DetectorDeSopro()
    _ambiente(d, 0, 30, umid=47.0)
    primeiro = _serie(d, 30, [70.0, 78.0, 80.0, 80.0, 79.0, 79.0] + [77.0 - 0.5 * s for s in range(14)])
    segundo = _serie(d, 50, [70.0, 70.0, 72.0, 74.0, 76.0, 77.0, 77.0])
    assert len(primeiro) == 1
    assert len(segundo) == 1


def test_sopros_mais_proximos_que_o_refratario_viram_um_so():
    d = DetectorDeSopro()
    _ambiente(d, 0, 30)
    perto = REFRATARIO_MS // 1000 - 4
    serie = [80.0] * 3 + [73.0] * perto + [85.0] * 3
    assert len(_serie(d, 30, serie)) == 1


def test_umidade_vazia_nao_quebra_nem_dispara():
    d = DetectorDeSopro()
    assert _serie(d, 0, [None] * 30) == []
    assert _serie(d, 30, [None] * 5, mq3=2400) == []


def test_ar_derivando_devagar_nao_vira_sopro_e_o_sopro_depois_e_achado():
    """Como p01 em 27/11: a umidade sobe ~0,05 por segundo antes do sopro."""
    d = DetectorDeSopro()
    assert _serie(d, 0, [44.0 + 0.05 * s for s in range(34)]) == []  # 44,0 → 45,65
    assert _serie(d, 34, [53.0, 68.0, 72.0]) == [34_000]


def test_leitura_repetida_pelo_broker_nao_confirma_sopro_sozinha():
    """O QoS 1 reentrega mensagens: a mesma leitura duas vezes não é um sopro."""
    d = DetectorDeSopro()
    _ambiente(d, 0, 30)
    pico = Leitura(t_ms=30_000, umid=90.0, mq3=1000)
    assert d.receber(pico) is None
    assert d.receber(pico) is None
    assert _ambiente(d, 31, 10) == []
