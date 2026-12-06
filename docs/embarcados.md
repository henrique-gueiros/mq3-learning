# Sistemas Embarcados — Sopro Seguro

Parte de Sistemas Embarcados: o circuito, o firmware da ESP32 com FreeRTOS, a comunicação por Wi-Fi e MQTT, o broker, o dashboard em tempo real e os bônus (IPv6 e alerta por Telegram). A visão geral do projeto está no [README](../README.md); os detalhes de configuração do firmware, no [`esp32-esp8266/README.md`](../esp32-esp8266/README.md).

## Sumário

- [Requisitos e como cada um é atendido](#requisitos-e-como-cada-um-é-atendido)
- [Hardware](#hardware)
- [Firmware](#firmware)
- [Comunicação MQTT](#comunicação-mqtt)
- [Do broker ao dashboard](#do-broker-ao-dashboard)
- [IPv6 (bônus)](#ipv6-bônus)
- [Alerta por Telegram (bônus)](#alerta-por-telegram-bônus)
- [Como gravar e testar a placa](#como-gravar-e-testar-a-placa)
- [Estado de teste](#estado-de-teste)

## Requisitos e como cada um é atendido

Critérios da disciplina (enunciado em `docs/`) e onde conferir cada um.

![Da placa ao alerta](site/arquitetura.png)

| Requisito | Como está implementado | Como foi verificado | Evidência |
| --- | --- | --- | --- |
| Microcontrolador com sensores | ESP32 DevKit lê MQ-3 (GPIO 34), MQ-135 (GPIO 35) e DHT11 (GPIO 4) a cada 1 s | 30 arquivos de sessão da placa no dataset (`ml/config/split.json`) | [esquemático e montagem](#esquemático-e-montagem) |
| Firmware com FreeRTOS | `tarefaSensores` (núcleo 1) e `tarefaRede` (núcleo 0) falam por fila; `vTaskDelayUntil` mantém o período; mutex na serial | `pio run` compila; `pio test -e native` testa o protocolo no PC | [Tarefas FreeRTOS](#tarefas-freertos), `esp32-esp8266/src/` |
| Conectividade Wi-Fi | reconexão automática; refaz o `WiFi.begin` depois de 30 s sem rede | testado na placa | `esp32-esp8266/src/rede.cpp` |
| Comunicação MQTT | tópicos `mq3/<placa>/{rodada,leituras,eventos,status,resultado}` em JSON; `status` retido com last will `offline`; fila de 120 leituras se o broker cai | contrato testado em `applications/coleta/tests/`; ponte e simulador publicam o mesmo formato | [Comunicação MQTT](#comunicação-mqtt) |
| Broker | Mosquitto no Docker; local sem senha, na VM com usuário, senha e ACL | Compose local e demo em soproseguro.com.br | `applications/mosquitto/`, `deploy/` |
| Coleta e persistência | ingestor grava cada leitura no PostgreSQL, sem duplicar (chave rodada + amostra) | testes do ingestor com Postgres descartável | `applications/coleta/ingestor.py`, `applications/db/` |
| Dashboard em tempo real | tela React por WebSocket: PPM, MQ-135, umidade, variação em relação ao ambiente, estado do sopro e classe do modelo | Vitest e Playwright com broker falso; streaming de teste com trechos reais | [print do Ao vivo](evidencias/tela-ao-vivo.png), [print da Análise](evidencias/tela-analise.png) |
| Repositório no GitHub | público; README, `docs/`, `applications/`, `esp32-esp8266/`, `schematics/`; commits de vários integrantes | — | [github.com/henrique-gueiros/mq3-learning](https://github.com/henrique-gueiros/mq3-learning) |
| Relatório SBC | artigo no template SBC, com códigos em apêndice | — | [`Projeto_Embarcados_Grupo15.pdf`](Projeto_Embarcados_Grupo15.pdf) |
| **Bônus:** IPv6 | rede do Compose com IPv6 e Mosquitto em `[::]:1883`; firmware com `WiFi.enableIpV6()` | coleta de ponta a ponta por IPv6 no Compose (03/12/2026): o simulador publicou 24 leituras no broker pelo endereço `fd00:5050:5a::4` e o ingestor gravou no Postgres; o serviço de alerta também conecta por IPv6 | [log e consulta](evidencias/coleta-ipv6.txt), [IPv6](#ipv6-bônus) |
| **Bônus:** alerta | serviço `alerta` manda Telegram quando o modelo diz `sob_efeito`, uma vez por sopro | mensagens recebidas no grupo de testes em 03/12/2026 | [print](evidencias/alerta-telegram.png) |

## Hardware

### Componentes

| Qtd. | Componente | Função |
| ---: | --- | --- |
| 1 | ESP32 DevKit (`esp32dev`) | leitura dos sensores, Wi-Fi e MQTT |
| 1 | MQ-3 | gás de álcool (leitura analógica) |
| 1 | MQ-135 | gases diversos (leitura analógica) |
| 1 | DHT11 | umidade e temperatura (digital) |
| — | protoboard, jumpers | montagem |

### Pinagem

| Sensor | Pino do sensor | ESP32 |
| --- | --- | --- |
| MQ-3 | AOUT | GPIO 34 (ADC) |
| MQ-135 | VCC / AOUT | 5 V / GPIO 35 (ADC); DOUT solto |
| DHT11 | VCC / DATA | 3V3 / GPIO 4 (o módulo de 3 pinos já tem o resistor de 10 kΩ) |
| LED da placa | — | GPIO 2: acende quando o MQ-3 passa da referência + 80 (só indicação local) |

Os pinos e tempos ficam em [`esp32-esp8266/include/config.h`](../esp32-esp8266/include/config.h).

### Esquemático e montagem

![Esquemático do circuito](../schematics/esquematico-circuito.png)

![Montagem física](../schematics/montagem-fisica.jpg)

### Cuidados elétricos

- **Saturação do ADC.** O ADC da ESP32 satura perto de 3,1 V. Leituras altas dos MQ ficam achatadas no topo da escala.
- **Alimentação.** Em 10/11 a alimentação dos sensores passou de ≈3,8 V para ≈4,8 V, e as leituras mudaram de faixa. Os dados de antes e depois do ajuste estão descritos na [EDA](../ml/EDA.md).
- **Aquecimento.** Os sensores MQ precisam de alguns minutos ligados para estabilizar.

## Firmware

PlatformIO com Arduino e FreeRTOS (`espressif32@7.0.1`, core arduino-esp32 2.0.17). Código em [`esp32-esp8266/`](../esp32-esp8266/).

### Tarefas FreeRTOS

| Tarefa | Núcleo / prioridade | O que faz |
| --- | --- | --- |
| `tarefaSensores` (`src/sensores.cpp`) | 1 / 2 | a cada 1 s (`vTaskDelayUntil`) lê MQ-3, MQ-135 e DHT11, calcula o PPM, acende o LED e põe uma `Leitura` na fila |
| `tarefaRede` (`src/rede.cpp`) | 0 / 1 | abre a rodada (UUID v4), numera as amostras, mantém Wi-Fi e MQTT (com last will), guarda até 120 leituras enquanto o broker está fora e acerta o relógio por NTP |

```text
tarefaSensores ──fila "leituras"──▶ tarefaRede ──▶ MQTT
```

- As tarefas só se falam pela fila (`include/filas.h`). A serial tem um mutex, para o log não sair misturado.
- O formato das mensagens (JSON, UUID, PPM) fica em `lib/protocolo/`, sem dependência do Arduino, e é testado no PC.
- Wi-Fi com reconexão automática: sem conexão por 30 s, a placa recomeça o `WiFi.begin`.
- Se o broker cair, a fila de pendentes guarda cerca de 2 min de leituras. Cheia, descarta a mais antiga.

### O que a placa não faz

- Não grava CSV e não tem botão: quem marca o início e o fim do sopro numa coleta rotulada é a **ponte serial** (Enter e `f`) ou o simulador.
- O PPM e o campo `alcool` calculados no firmware aparecem na tela, mas nunca são rótulo, feature de treino ou decisão.

## Comunicação MQTT

Contrato único, usado por placa, ponte, simulador, ingestor, modelo e tela (`applications/coleta/mensagens.py`). JSON, com `null` para leituras ausentes.

| Tópico | Quem publica | Conteúdo |
| --- | --- | --- |
| `mq3/<placa>/rodada` | placa, ponte, simulador | `rodada_id`, caso, participante, início, origem; **retida** |
| `mq3/<placa>/leituras` | idem | uma leitura por segundo: `t_ms`, `mq3_raw`, `mq135_raw`, `humidity_pct`, `temperature_c`, `ppm` |
| `mq3/<placa>/eventos` | ponte, simulador | `sopro_inicio`, `sopro_fim`, `rodada_fim` |
| `mq3/<placa>/status` | placa, ponte | `online` / `offline`; **retida**; `offline` é o last will |
| `mq3/<placa>/resultado` | servidor do modelo | classe (`sob_efeito` / `sem_efeito`), probabilidades e instante |

O firmware publica com `PubSubClient`, que só faz QoS 0 nas leituras; o last will vai em QoS 1. Ponte, simulador e serviços publicam em QoS 1.

Exemplo de leitura:

```json
{"rodada_id": "5f0c…", "amostra": 42, "t_ms": 42000, "mq3_raw": 1180, "ppm": 0.41,
 "mq135_raw": 463, "temperature_c": 25.0, "humidity_pct": 78.2}
```

## Do broker ao dashboard

1. O **Mosquitto** (porta 1883, e WebSocket para o navegador) recebe as mensagens.
2. O **ingestor** grava cada leitura no PostgreSQL. A mesma amostra da mesma rodada não entra duas vezes.
3. O **servidor do modelo** classifica o sopro: no fim de cada sopro marcado ou, com a placa sozinha, em cada sopro que ele mesmo detecta pela subida da umidade, a mesma regra que pinta o sopro na tela (sem ninguém marcar). Ele publica em `mq3/<placa>/resultado`.
4. A **tela React** assina os tópicos por WebSocket:
   - **Ao vivo:** PPM, MQ-135 e umidade com a variação em relação ao ar do ambiente, gráfico que segue os últimos 3 min e guarda 30 min de histórico (arrastando ou pela barra de baixo), estado do sopro e a classe do modelo com o alerta.
   - **Análise:** comparação entre os casos, a partir da API somente leitura.
   - **Modelo:** sopros de exemplo para classificar sem a placa.

![Aba Ao vivo: leituras, linha de base do ambiente, sopros e a classe do modelo](evidencias/tela-ao-vivo.png)

## IPv6 (bônus)

- A rede do Docker Compose tem IPv6 (`fd00:5050:5a::/64`) e o Mosquitto escuta em `[::]:1883`.
- **Verificado em 03/12/2026:** de dentro da rede do Compose, o simulador publicou uma sessão real (24 leituras) no broker pelo endereço IPv6 dele (`fd00:5050:5a::4`). O log do Mosquitto registra a conexão vinda de `fd00:5050:5a::3`, e o ingestor gravou as 24 leituras no PostgreSQL. O serviço `alerta` também se conecta ao broker por IPv6. Log e consulta em [`evidencias/coleta-ipv6.txt`](evidencias/coleta-ipv6.txt). Para repetir:

  ```bash
  M6=$(docker inspect $(docker compose ps -q mosquitto) --format '{{range .NetworkSettings.Networks}}{{.GlobalIPv6Address}}{{end}}')
  docker compose run --rm --no-deps -e MQTT_HOST=$M6 -v "$PWD":/repo -w /repo/applications ingestor \
    sh -c "pip install -q numpy pandas && python -m coleta.simulador /repo/ml/data/raw/sessions/2026-11-27_p03_sopro_sem_alcool_1.csv --caso clean --participante teste-ipv6 --placa placa-ipv6"
  docker compose logs mosquitto | grep fd00
  ```

- Teste rápido do host:

  ```bash
  mosquitto_sub -h ::1 -t 'mq3/+/leituras' -v
  ```

- O firmware chama `WiFi.enableIpV6()` e usa um cliente TCP próprio (`src/cliente_tcp.cpp`) que aceita broker por endereço IPv6. Na placa, isso depende de o roteador anunciar um prefixo IPv6 e **ainda não foi testado em hardware**.

## Alerta por Telegram (bônus)

O serviço `alerta` (`services/mq3mqtt/alerta.py`) assina `mq3/+/resultado` e manda uma mensagem quando o modelo indica `sob_efeito`, uma vez por sopro. O texto diz "bebeu, nas condições do experimento" e não afirma concentração. Alertas do streaming de teste chegam marcados como teste.

1. Crie um bot com o @BotFather e guarde o token.
2. Crie um grupo, adicione o bot e mande uma mensagem no grupo.
3. Abra `https://api.telegram.org/bot<TOKEN>/getUpdates` e copie o `chat.id` do grupo (número negativo).
4. No `.env`: `TELEGRAM_TOKEN=…` e `TELEGRAM_CHAT_ID=…`.
5. `docker compose up -d --force-recreate alerta`. O log mostra `alerta enviado` a cada envio:

   ```bash
   docker compose logs -f alerta
   ```

Sem token, o serviço só registra o alerta no log.

**Evidência (03/12/2026):** alertas do streaming de teste recebidos no grupo "Sopro Seguro - testes". Cada mensagem diz o instante do sopro, a classe `sob efeito`, a probabilidade do modelo e que não é medida de concentração.

<img src="evidencias/alerta-telegram.png" alt="Alertas do Sopro Seguro no grupo do Telegram" width="320">

## Como gravar e testar a placa

```bash
cd esp32-esp8266
cp include/segredos.exemplo.h include/segredos.h   # Wi-Fi, MQTT_HOST e PLACA
pio run -t upload
pio device monitor
```

Com o Compose no ar, confira as mensagens:

```bash
mosquitto_sub -h localhost -t 'mq3/#' -v
```

Esperado: `status` `online`, a `rodada` (retida) e uma `leituras` por segundo. Ao desligar a placa, o broker publica `offline` (last will).

Testes do protocolo no PC, sem placa:

```bash
pio test -e native
```

## Estado de teste

| Item | Situação |
| --- | --- |
| Compilação (`pio run`) | testado |
| Protocolo no PC (`pio test -e native`) | testado |
| Leitura dos três sensores e CSV (firmware de coleta) | usado em toda a coleta da equipe |
| Wi-Fi, MQTT, last will e reconexão com o firmware FreeRTOS | testado na placa |
| IPv6 no broker, simulador, ingestor e alerta (Compose) | testado (03/12/2026), [log](evidencias/coleta-ipv6.txt) |
| IPv6 na placa | firmware pronto (`WiFi.enableIpV6()`, `MQTT_USAR_IPV6`); depende de rede Wi-Fi com IPv6, não testado |
| Broker, ingestor, modelo e dashboard pela ponte e pelo simulador | testado |
| Alerta pelo Telegram | testado (03/12/2026), [print](evidencias/alerta-telegram.png) |
