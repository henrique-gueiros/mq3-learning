"""Detecção do sopro quando ninguém marca (a placa sozinha publica as leituras).

Decide só **quando** classificar, nunca a classe: quem diz se a pessoa bebeu é o
modelo, olhando o sopro detectado como olharia um sopro marcado.

Ideia: o ar expirado sobe a umidade; o álcool sobe o MQ-3 cru. Um sopro é a
umidade **ou** o MQ-3 subirem em relação ao ar de pouco antes, por duas
leituras seguidas:

- umidade: contra a **mínima** dos últimos 15 s (o DHT11 anda de 1 em 1 ponto e
  repete o valor, então a mínima é o ar parado);
- MQ-3: contra a **mediana** dos últimos 15 s (o ADC oscila ~±100 em ar parado,
  e a mínima pegaria um vale de ruído).

A comparação é com o ar de antes, não com um valor fixo: no ambiente da
demonstração a umidade passa de 70%, e um corte em 60% veria "sopro" o tempo
todo. E é com os últimos 15 s, não com o ar de antes do primeiro sopro: nas
sessões de 27/11 o 2º e o 3º sopro começam com a umidade ainda caindo do
anterior (p03: de ~75% para ~81%).

Depois de um sopro, ``REFRATARIO_MS`` sem procurar, e o "ar de antes" recomeça
dali: enquanto a umidade só desce, nada sobe sobre a mínima. Limitação: dois
sopros a menos de 30 s um do outro dividem as janelas de 15 s antes e 30 s
depois, como já acontecia nas sessões de treino com vários sopros seguidos.

O início do sopro é a primeira leitura acima do ar de antes, como os trios do
treino (primeira leitura com umidade >= 60%, ou com PPM alto na bebida). Uma
leitura repetida (o broker reentrega com QoS 1) é ignorada.

Os números são HIPÓTESE, conferidos nas sessões de 27/11 e nos arquivos de
álcool e ambiente de ``ml/data/placa/``; devem ser revistos com sessões novas.
O ``ppm`` e o ``alcool`` do firmware não entram (AGENTS.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import median
from typing import List, Optional

SUBIDA_UMIDADE = 4.0  # pontos de umidade acima da mínima recente
SUBIDA_MQ3 = 300  # contagens do ADC acima da mediana recente (o mesmo da heurística da tela)
CONFIRMAR = 2  # leituras seguidas acima para confirmar o sopro
JANELA_ANTES_MS = 15_000  # "ar de antes": os 15 s anteriores (BEFORE_SECONDS do treino)
ESPERA_INICIAL_MS = 10_000  # no começo da rodada, 10 s de ar antes de procurar o 1º sopro
MIN_LEITURAS_ANTES = 3  # o "ar de antes" precisa de 3 leituras (a placa manda ~1 a cada 1,5 s)
REFRATARIO_MS = 12_000  # depois de um sopro, sem procurar outro (o roteiro dá ~20 s entre sopros)


@dataclass(frozen=True)
class Leitura:
    """O que a detecção usa de uma leitura da placa."""

    t_ms: int
    umid: Optional[float]
    mq3: Optional[float]


def _subiu(valor: Optional[float], referencia: Optional[float], limite: float) -> bool:
    return valor is not None and referencia is not None and valor - referencia >= limite


@dataclass
class DetectorDeSopro:
    """Uma instância por rodada. ``receber`` devolve o ``t_ms`` do início de cada sopro."""

    _antes: List[Leitura] = field(default_factory=list)
    _primeira_ms: Optional[int] = None
    _ultima_ms: Optional[int] = None
    _acima: int = 0
    _inicio_candidato_ms: int = 0
    _refratario_ate_ms: Optional[int] = None

    def receber(self, leitura: Leitura) -> Optional[int]:
        """Avança com uma leitura; devolve o início do sopro quando ele se confirma."""
        if self._ultima_ms is not None and leitura.t_ms <= self._ultima_ms:
            return None  # repetida ou fora de ordem
        self._ultima_ms = leitura.t_ms
        if self._refratario_ate_ms is not None:
            if leitura.t_ms < self._refratario_ate_ms:
                return None
            self._refratario_ate_ms = None
            self._antes = []
        if self._primeira_ms is None:
            self._primeira_ms = leitura.t_ms

        self._antes = [l for l in self._antes if l.t_ms > leitura.t_ms - JANELA_ANTES_MS]
        pronto = leitura.t_ms - self._primeira_ms >= ESPERA_INICIAL_MS and len(self._antes) >= MIN_LEITURAS_ANTES
        if pronto and self._acima_do_antes(leitura):
            self._acima += 1
            if self._acima == 1:
                self._inicio_candidato_ms = leitura.t_ms
            if self._acima >= CONFIRMAR:
                self._acima = 0
                self._refratario_ate_ms = leitura.t_ms + REFRATARIO_MS
                return self._inicio_candidato_ms
            return None  # a leitura acima não entra no "ar de antes"
        self._acima = 0
        self._antes.append(leitura)
        return None

    def _acima_do_antes(self, leitura: Leitura) -> bool:
        umidades = [l.umid for l in self._antes if l.umid is not None]
        mq3s = [l.mq3 for l in self._antes if l.mq3 is not None]
        return _subiu(leitura.umid, min(umidades) if umidades else None, SUBIDA_UMIDADE) or _subiu(
            leitura.mq3, median(mq3s) if mq3s else None, SUBIDA_MQ3
        )
