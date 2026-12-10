<p align="center">
  <img src="applications/frontend/public/favicon.svg" alt="Logo do Sopro Seguro" width="96">
</p>

<h1 align="center">Sopro Seguro</h1>

<p align="center">
  <a href="https://soproseguro.com.br"><img alt="Demo no ar" src="https://img.shields.io/badge/demo-soproseguro.com.br-success?style=for-the-badge&logo=googlechrome&logoColor=white"></a>
  <img alt="Testes" src="https://img.shields.io/badge/testes-ml_137_%C2%B7_applications_130_%C2%B7_firmware_14-brightgreen?style=for-the-badge&logo=pytest&logoColor=white">
</p>

| Área | Stack |
| --- | --- |
| **Hardware** | <img alt="ESP32 esp32dev" src="https://img.shields.io/badge/ESP32-esp32dev-E7352C?style=flat-square&logo=espressif&logoColor=E7352C&labelColor=1F2328"> <img alt="FreeRTOS Arduino core 2.0.17" src="https://img.shields.io/badge/FreeRTOS-Arduino_core_2.0.17-2E7D32?style=flat-square&logo=arduino&logoColor=2E7D32&labelColor=1F2328"> <img alt="PlatformIO espressif32 7.0.1" src="https://img.shields.io/badge/PlatformIO-espressif32_7.0.1-F5822A?style=flat-square&logo=platformio&logoColor=F5822A&labelColor=1F2328"> <img alt="C++ firmware" src="https://img.shields.io/badge/C%2B%2B-firmware-00599C?style=flat-square&logo=cplusplus&logoColor=00599C&labelColor=1F2328"> |
| **Comunicação** | <img alt="MQTT Mosquitto 2" src="https://img.shields.io/badge/MQTT-Mosquitto_2-660066?style=flat-square&logo=mqtt&logoColor=660066&labelColor=1F2328"> <img alt="Wi-Fi IPv4 + IPv6" src="https://img.shields.io/badge/Wi--Fi-IPv4_%2B_IPv6-1565C0?style=flat-square&logo=espressif&logoColor=1565C0&labelColor=1F2328"> <img alt="Telegram alerta" src="https://img.shields.io/badge/Telegram-alerta-26A5E4?style=flat-square&logo=telegram&logoColor=26A5E4&labelColor=1F2328"> |
| **Back-end e dados** | <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=3776AB&labelColor=1F2328"> <img alt="FastAPI 0.115+" src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat-square&logo=fastapi&logoColor=009688&labelColor=1F2328"> <img alt="PostgreSQL 16" src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=4169E1&labelColor=1F2328"> <img alt="Docker Compose 1 comando" src="https://img.shields.io/badge/Docker_Compose-1_comando-2496ED?style=flat-square&logo=docker&logoColor=2496ED&labelColor=1F2328"> |
| **Machine learning** | <img alt="scikit-learn 1.6.1" src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=F7931E&labelColor=1F2328"> <img alt="pandas 2.1+" src="https://img.shields.io/badge/pandas-2.1%2B-150458?style=flat-square&logo=pandas&logoColor=150458&labelColor=1F2328"> <img alt="Apache Airflow 2.10.5" src="https://img.shields.io/badge/Apache_Airflow-2.10.5-017CEE?style=flat-square&logo=apacheairflow&logoColor=017CEE&labelColor=1F2328"> <img alt="MLflow 2.17.2" src="https://img.shields.io/badge/MLflow-2.17.2-0194E2?style=flat-square&logo=mlflow&logoColor=0194E2&labelColor=1F2328"> <img alt="Jupyter EDA" src="https://img.shields.io/badge/Jupyter-EDA-F37626?style=flat-square&logo=jupyter&logoColor=F37626&labelColor=1F2328"> |
| **Front-end** | <img alt="React 19" src="https://img.shields.io/badge/React-19-20232A?style=flat-square&logo=react&logoColor=61DAFB&labelColor=1F2328"> <img alt="TypeScript 7.0" src="https://img.shields.io/badge/TypeScript-7.0-3178C6?style=flat-square&logo=typescript&logoColor=3178C6&labelColor=1F2328"> <img alt="Vite 8" src="https://img.shields.io/badge/Vite-8-646CFF?style=flat-square&logo=vite&logoColor=646CFF&labelColor=1F2328"> <img alt="nginx 1.27" src="https://img.shields.io/badge/nginx-1.27-009639?style=flat-square&logo=nginx&logoColor=009639&labelColor=1F2328"> <img alt="Playwright e2e" src="https://img.shields.io/badge/Playwright-e2e-2EAD33?style=flat-square&logo=testinglibrary&logoColor=2EAD33&labelColor=1F2328"> |

**Detector de álcool para carros com ESP32 e machine learning.** Três sensores (MQ-3, MQ-135 e DHT11) leem o sopro do motorista. O firmware publica as leituras por Wi-Fi e MQTT. Um modelo treinado com os dados da própria equipe classifica cada sopro, e a tela e o Telegram avisam quando a pessoa bebeu.

Projeto acadêmico da CESAR School, 6º período (2026.2), para as disciplinas **Projetos de Sistemas Embarcados** (Grupo 15) e **Machine Learning**.

**Demo no ar:** [soproseguro.com.br](https://soproseguro.com.br) (streaming de teste e aba Modelo, sem precisar da placa).

> **Se o link não abrir** (a VM do laboratório pode estar desligada) **ou algum gráfico não aparecer**, rode o sistema localmente: o passo a passo está em [Como rodar](#como-rodar) e leva uns 10 minutos. Localmente, todas as abas e gráficos aparecem.

> **Não é um etilômetro.** O sistema não mede concentração (mg/L). `sob_efeito` quer dizer "bebeu, nas condições do experimento", não laudo. Bloquear o carro não faz parte do protótipo.

![Da placa ao alerta](docs/site/arquitetura.png)

## Sumário

- [O problema e a proposta](#o-problema-e-a-proposta)
- [O que o modelo prevê](#o-que-o-modelo-prevê)
- [Linha do tempo do projeto](#linha-do-tempo-do-projeto)
- [Arquitetura](#arquitetura)
- [Hardware](#hardware)
- [A tela](#a-tela)
- [Como rodar](#como-rodar)
- [Deploy na nuvem](#deploy-na-nuvem)
- [Como testar sem a placa](#como-testar-sem-a-placa)
- [O que os dados mostraram](#o-que-os-dados-mostraram)
- [Resultados do modelo](#resultados-do-modelo)
- [Requisitos das disciplinas](#requisitos-das-disciplinas)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Documentação](#documentação)
- [Escopo e próximos passos](#escopo-e-próximos-passos)
- [Ética e segurança](#ética-e-segurança)
- [Equipe](#equipe)

## O problema e a proposta

Dirigir depois de beber continua sendo uma causa importante de acidentes. Um detector embarcado no carro só é útil se não disparar com o que não é bebida: perfume, álcool em gel nas mãos ou o vapor no ar do carro. Um sensor de álcool sozinho (MQ-3) não separa esses casos.

A proposta junta três sinais que reagem de formas diferentes ao sopro:

| Sensor | O que mede | Por que importa |
| --- | --- | --- |
| **MQ-3** | gases de álcool | sobe com bebida, mas também com perfume e álcool em gel |
| **MQ-135** | gases diversos (qualidade do ar) | ajuda a diferenciar o perfil do vapor |
| **DHT11** | umidade e temperatura | o hálito é úmido; vapor no ambiente, não |

Em vez de um limiar fixo, um modelo de machine learning aprende, com sopros reais coletados pela equipe, a combinação que indica bebida.

## O que o modelo prevê

Cada tentativa de sopro recebe uma de duas classes:

| Classe | Significado |
| --- | --- |
| `sob_efeito` | a pessoa bebeu (`drink`) |
| `sem_efeito` | a pessoa não bebeu: ar limpo, sopro sem álcool, perfume, álcool em gel, borrifo |

O rótulo de treino vem do que a equipe anotou na coleta (`condition` no `ml/data/raw/attempts.csv`), nunca de um limiar de sensor. A tela mostra o PPM calculado pelo firmware, o MQ-135 e a umidade, mas quem decide é o modelo.

**Enxaguante bucal fica fora do que o modelo promete separar.** É um caso muito específico e difícil de acontecer: logo depois de um enxaguante o sensor vê álcool de verdade na boca; a orientação é soprar de novo alguns minutos depois. Motivo e números em [Escopo](#escopo-e-próximos-passos).

## Linha do tempo do projeto

Resumo do [diário de progresso](docs/relatorio/diario-progresso.md) que a equipe escreveu dia a dia. Cada decisão do modelo vem de um desses dias.

| Data | O que aconteceu | O que mudou no projeto |
| --- | --- | --- |
| 15/10 | Montagem do primeiro circuito (ESP32, MQ-3, DHT11) | Disposição dos sensores para um sopro atingir todos |
| 20/10 | Testes com um copo com papel e álcool em gel | O álcool sobe no MQ-3 sem mexer na umidade; o sopro mexe na umidade. Nasce a ideia de cruzar os sensores |
| 22/10 | Janela padrão de 60 s, uma leitura por segundo | Origem do recorte de cada sopro (15 s antes e 30 s depois) |
| 27/10 | Compra do MQ-135 | A decisão deixa de depender só da umidade |
| 29/10 | Ambiente aberto × fechado | Só a temperatura muda; vira a régua dos três padrões (só MQ-3, MQ-3 + MQ-135, os três) |
| 03/11 | Primeiros CSVs rotulados | Um arquivo, um tipo de situação |
| 05/11 | Teste prático à noite, com MQTT | A umidade aparece como o primeiro sinal de hálito |
| 10/11 | Multímetro mostra ≈3,8 V no sensor por mau contato; corrigido para ≈4,8 V | A escala do MQ-3 muda; o dataset é refeito a partir de 12/11 |
| 12/11 | Coleta com bebida, perfume e forma de soprar | Perfume não passa de 0,8 PPM; boca aberta separa mais; temperatura sai das features |
| 13–14/11 | Circuito lendo o ambiente no fim de semana | Base de ar ambiente com volume |
| 17/11 | Checkpoint de Embarcados ([PDF](docs/entregas/checkpoint-embarcados-grupo15.pdf)) | Dashboard e MQTT funcionando |
| 18/11 | Orientação com o prof. Diego Bezerra | Prioridade na esteira: preparar, disponibilizar, treinar, testar |
| 17–24/11 | Airflow, aba Modelo e caso básico de demonstração | Esteira automática; teste sem hardware na tela |
| 24/11 | Resultado alto num recorte favorável cai na seleção difícil | Mais coleta de bebida; treino e teste separados por arquivo inteiro |
| 27/11 | Sopros sem álcool de três participantes | Mostra que a umidade sozinha não decide ([seção 9 da EDA](ml/EDA.md#9-sopros-sem-álcool-2711)) |
| 03/12 | Deploy em https://soproseguro.com.br, alerta no Telegram e coleta por IPv6 verificada | Entrega |

## Arquitetura

```mermaid
flowchart LR
    subgraph Placa["ESP32 · FreeRTOS"]
        S[MQ-3 · MQ-135 · DHT11] --> T1[tarefa de sensores]
        T1 -- fila --> T2[tarefa de rede]
    end
    T2 -- "Wi-Fi · MQTT<br/>mq3/placa/leituras" --> B[(Mosquitto<br/>IPv4 + IPv6)]
    P[ponte serial / simulador] -- MQTT --> B
    B --> I[ingestor] --> DB[(PostgreSQL)]
    B --> M[servidor do modelo]
    M -- lê a rodada --> DB
    M -- "mq3/placa/resultado" --> B
    B --> A[alerta Telegram]
    DB --> API[API FastAPI]
    B -- WebSocket --> UI[tela React]
    API --> UI
    DB --> AF[Airflow · DAG dataset_para_treino] --> ML[treino scikit-learn] --> MF[(MLflow)]
    ML -- sob_efeito.joblib --> M
```

- A **ESP32** lê os sensores a cada 1 s numa tarefa FreeRTOS e entrega as leituras por fila à tarefa de rede, que publica no MQTT.
- O **Mosquitto** distribui as mensagens. O **ingestor** grava no PostgreSQL sem duplicar.
- O **servidor do modelo** recorta cada sopro como no treino e publica a classe em `mq3/<placa>/resultado`.
- A **tela React** mostra as leituras ao vivo (WebSocket), a classe do modelo e as análises (API). O serviço de **alerta** manda a detecção pelo Telegram.
- O **Airflow** prepara o dataset a partir do banco, e o **MLflow** registra cada treino.

Um sopro, do sensor ao alerta:

```mermaid
sequenceDiagram
    participant E as ESP32
    participant B as Mosquitto
    participant I as ingestor
    participant D as PostgreSQL
    participant M as servidor do modelo
    participant T as tela React
    participant A as alerta (Telegram)
    E->>B: mq3/placa/leituras (1 por segundo)
    B->>I: leitura
    I->>D: grava (sem duplicar)
    B-->>T: leitura ao vivo (WebSocket)
    B->>M: leituras da janela
    M->>M: recorta 15 s antes e 30 s depois e classifica
    M->>B: mq3/placa/resultado
    B-->>T: classe e probabilidades
    B->>A: sob_efeito
    A-->>A: mensagem no grupo
```

Tudo sobe com um comando (Docker Compose). Contratos MQTT, banco, portas e decisões de projeto estão em [`ARCHITECTURE.md`](ARCHITECTURE.md).

## Hardware

| Componente | Ligação na ESP32 (`esp32dev`) |
| --- | --- |
| MQ-3 (álcool) | AOUT → GPIO 34 |
| MQ-135 (gases) | VCC 5 V, AOUT → GPIO 35 |
| DHT11 (umidade e temperatura) | VCC 3V3, DATA → GPIO 4 |
| LED da placa | GPIO 2 (indicação local, não decide nada) |

| Esquemático | Montagem física | Protótipo na caixa |
| --- | --- | --- |
| ![Esquemático do circuito](schematics/esquematico-circuito.png) | ![Montagem física](schematics/montagem-fisica.jpg) | ![Protótipo na caixa de MDF, com MQ-3, DHT11 e MQ-135 à mostra](schematics/prototipo-caixa.jpg) |

Firmware, tarefas FreeRTOS, MQTT, IPv6 e alertas: [`docs/embarcados.md`](docs/embarcados.md).

## A tela

**Ao vivo** — streaming de teste com trechos reais: o sopro com álcool sai `sob efeito` (79,5%), com o alerta; os dois anteriores saíram `sem efeito`.

![Aba Ao vivo durante o streaming de teste](docs/evidencias/tela-ao-vivo.png)

| Modelo: sopros de exemplo classificados sem a placa | Análise: comparação entre os casos da coleta |
| --- | --- |
| <img src="docs/evidencias/tela-modelo.png" alt="Aba Modelo" width="420"> | <img src="docs/evidencias/tela-analise.png" alt="Análise" width="420"> |

## Como rodar

Use este caminho quando o [deploy](https://soproseguro.com.br) não estiver no ar.

**Pré-requisitos:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (com Compose) e uns 4 GB de memória livres para o Docker (o Airflow é o mais pesado). Não precisa da placa nem de Python. Para gravar o firmware na placa, VS Code com PlatformIO.

**Passo a passo:**

1. Baixe o repositório e crie o arquivo de ambiente:

   ```bash
   git clone https://github.com/henrique-gueiros/mq3-learning.git
   cd mq3-learning
   cp .env.example .env   # troque as senhas; o Telegram é opcional
   ```

2. Suba tudo (a primeira vez demora alguns minutos, por causa do build):

   ```bash
   docker compose up -d --build
   ```

3. Importe as sessões da coleta, para a aba Análise ter gráficos (é seguro repetir):

   ```bash
   sh deploy/importar-lote.sh
   ```

4. Confira que o modelo carregou (deve responder `{"ok": true, "modelo": true}`):

   ```bash
   curl -s localhost:8010/modelo/saude
   ```

5. Abra http://localhost:8080. Na aba **Ao vivo**, clique em "Iniciar streaming"; na aba **Modelo**, mande um sopro de exemplo; na aba **Análise**, veja os gráficos da coleta.

Para parar: `docker compose down` (os dados ficam no volume; `docker compose down -v` apaga tudo).

| Serviço | Endereço |
| --- | --- |
| Tela (ao vivo, análise e aba Modelo) | http://localhost:8080 |
| API (somente leitura, OpenAPI) | http://localhost:8000/api/docs |
| Servidor do modelo | http://localhost:8010/modelo/saude |
| Airflow (DAG `dataset_para_treino`) | http://localhost:8088 |
| MLflow | http://localhost:5050 |
| MQTT | `localhost:1883` (IPv4 e IPv6) |
| PostgreSQL | `127.0.0.1:5432` |

O usuário do Airflow é `admin`. A senha é gerada na primeira subida:

```bash
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

**Dados para a aba Análise.** O banco começa vazio; o passo 3 importa o lote de sessões da equipe (os CSVs de `ml/data/placa/` listados em `applications/dados/lote-2026-11.csv`). O mesmo pelo ambiente Python:

```bash
python3 -m venv ml/.venv && source ml/.venv/bin/activate
pip install -r ml/requirements.txt -r applications/coleta/requirements.txt
cd applications && python -m coleta.lote
```

**Com a placa.** Grave Wi-Fi, broker e nome da placa em `esp32-esp8266/include/segredos.h` (copie de `segredos.exemplo.h`) e rode `pio run -t upload`. Passo a passo em [`docs/embarcados.md`](docs/embarcados.md).

## Deploy na nuvem

A demo pública roda numa VM com `docker-compose.prod.yml`: broker, banco, ingestor, API, tela, servidor do modelo e alerta. Airflow e MLflow ficam fora da VM (rodam no notebook da equipe), e o modelo servido vem do repositório (`ml/models/sob_efeito.joblib`).

Diferenças em relação ao Compose local:

- **MQTT com usuário e senha** (`allow_anonymous false`) e permissões por usuário em `deploy/acl`: a placa publica, os serviços leem e escrevem, a tela só lê. A senha da placa vai em `MQTT_USUARIO`/`MQTT_SENHA` do `segredos.h`.
- **HTTPS com Let's Encrypt** (`deploy/https.sh`): a porta 80 redireciona para a 443. Ficam abertas só a 80, a 443 (tela) e a 1883 (MQTT); API e modelo são acessados pela tela (`/api`, `/modelo/`, `/mqtt`).
- **Sem IPv6:** o bônus de IPv6 está no Compose local.

Na VM, na raiz do repositório:

```bash
sh deploy/preparar.sh   # cria o .env, gera as senhas do MQTT e o deploy/passwd
docker compose -f docker-compose.prod.yml up -d --build
sudo sh deploy/https.sh   # certificado do domínio; vale 90 dias (renovar: sudo sh deploy/https.sh renovar)
sh deploy/importar-lote.sh prod   # sessões da coleta no banco, para a aba Análise
```

`deploy/passwd`, `deploy/letsencrypt/` e o `.env` nunca vão para o Git.

## Como testar sem a placa

Para quem vai testar o sistema, o guia completo está em [`docs/guia-de-teste.md`](docs/guia-de-teste.md). O resumo:

1. **Streaming de teste.** Na aba Ao vivo, o botão "Iniciar streaming" repete três trechos reais da coleta: um sopro sem álcool, perfume no ar e um sopro com álcool. Os três vêm de arquivos que o modelo não viu no treino. A tela mostra o sopro na hora e a classe do modelo logo depois.
2. **Aba Modelo.** Quatro sopros de exemplo (perfume, bebida, sopro sem álcool e ar ambiente) para mandar ao modelo com um clique.
3. **Simulador.** Republica um CSV real pelo MQTT, como se fosse a placa:

   ```bash
   cd applications && source ../ml/.venv/bin/activate
   python -m coleta.simulador ../ml/data/placa/leituras.csv --caso clean --participante p00 --sopros 30 --intervalo 0.2
   ```

Testes automatizados:

| Parte | Comando |
| --- | --- |
| Machine learning | `cd ml && python -m pytest` |
| Coleta, API e banco | `cd applications && python -m pytest` (os de banco pedem um Postgres descartável; veja `applications/AGENTS.md`) |
| Servidor do modelo e alerta | `cd services && PYTHONPATH=.:../ml python -m pytest` |
| Tela | `cd applications/frontend && npm test` e `npm run e2e` |
| Firmware (no PC) | `cd esp32-esp8266 && pio test -e native` |

## O que os dados mostraram

A análise exploratória ([`ml/EDA.md`](ml/EDA.md), notebook em [`ml/notebooks/01_eda.ipynb`](ml/notebooks/01_eda.ipynb)) testa as hipóteses do diário, uma por seção. Dois resultados explicam o modelo:

- **No lote de treino, a umidade separa as classes quase sozinha** (AUC 0,998), como a equipe esperava em 20/10 e 05/11.
- **Mas soprar sem ter bebido também sobe a umidade** (27/11): a subida mediana foi 17,3 contra 6,0 na bebida, enquanto o MQ-3 subiu 55 contra 263,5. Por isso o modelo usa os três sensores, e ele classificou os seis sopros sem álcool como `sem_efeito`.

| Umidade por classe (lote) | Sopro sem álcool × bebida (27/11) |
| --- | --- |
| <img src="ml/reports/figuras_eda/04_umidade_por_classe.png" alt="Umidade por classe" width="420"> | <img src="ml/reports/figuras_eda/09_sopro_sem_alcool.png" alt="Sopro sem álcool comparado com bebida" width="420"> |

No gráfico da direita, "sem_efeito do lote" inclui o perfume (tem álcool e sobe o MQ-3) e amostras avulsas de ambiente; por isso o MQ-3 desse grupo vai longe. O ponto da figura é o sopro sem álcool: umidade alta como na bebida, MQ-3 e MQ-135 quase parados.

## Resultados do modelo

Evidência no MLflow e no Airflow: [runs](docs/evidencias/mlflow-runs.jpg), [modelo final](docs/evidencias/mlflow-modelo-final.jpg), [DAG](docs/evidencias/airflow-dag.jpg).

Modelo em produção: **floresta aleatória** (scikit-learn 1.6.1) com 17 features dos três sensores, profundidade 3, folha mínima 3, sem peso de classe, decisão no 0,5. Treinado em 9.457 tentativas e avaliado num teste com arquivos inteiros que o treino não viu, na proporção real das classes (retreino de 03/12/2026 pelo DAG do Airflow, `ml/reports/final.json`):

| Métrica (teste) | Valor |
| --- | ---: |
| Acurácia balanceada | 0,905 |
| Recall de `sob_efeito` (bebidas detectadas) | 0,814 (96 de 118) |
| Precisão de `sob_efeito` | 0,881 |
| Acerto de `sem_efeito` | 0,996 (3.130 de 3.143) |
| F1 macro | 0,920 |
| ROC AUC | 0,985 |

Na validação cruzada por arquivo (4 folds, as duas classes em cada um):

| Modelo | F1 macro (média ± desvio) |
| --- | ---: |
| Baseline (`DummyClassifier`) | 0,497 ± 0,029 |
| KNN | 0,878 ± 0,091 |
| Árvore de decisão | 0,874 ± 0,156 |
| **Floresta aleatória** | **0,914 ± 0,077** |

| Matriz de confusão (teste) | F1 por modelo (validação cruzada) |
| --- | --- |
| <img src="ml/reports/figuras/matriz_confusao.png" alt="Matriz de confusão" width="420"> | <img src="ml/reports/figuras/f1_por_modelo.png" alt="F1 por modelo" width="420"> |

Comparação de modelos (baseline, KNN, árvore e floresta), busca de hiperparâmetros, validação cruzada por arquivo e curvas: [`ml/README.md`](ml/README.md). Análise exploratória: [`ml/EDA.md`](ml/EDA.md).

## Requisitos das disciplinas

### Sistemas Embarcados

A tabela completa, com como cada item foi verificado, está em [`docs/embarcados.md`](docs/embarcados.md#requisitos-e-como-cada-um-é-atendido).

| Critério | Como o projeto atende | Onde |
| --- | --- | --- |
| ESP32 com sensores | MQ-3, MQ-135 e DHT11 | [`docs/embarcados.md`](docs/embarcados.md) |
| Componentes eletrônicos | protoboard, jumpers e LED (GPIO 2) que acende quando o MQ-3 sobe; pinagem no esquemático | `schematics/`, `esp32-esp8266/include/config.h` |
| Firmware com FreeRTOS | duas tarefas fixadas em núcleos, comunicação por fila, `vTaskDelayUntil` | `esp32-esp8266/src/` |
| Wi-Fi e MQTT | publica `rodada`, `leituras` e `status` (last will) | `esp32-esp8266/src/rede.cpp` |
| Broker MQTT | Mosquitto no Docker | `applications/mosquitto/` |
| Aplicação web e banco | API FastAPI, PostgreSQL e tela React | `applications/` |
| Dashboard em tempo real | aba Ao vivo por WebSocket, com a classe do modelo | `applications/frontend/` |
| **Bônus:** IPv6 | rede do Compose com IPv6; Mosquitto em `[::]:1883`; firmware com `WiFi.enableIpV6()`; coleta de ponta a ponta por IPv6 verificada em 03/12 | [log e consulta](docs/evidencias/coleta-ipv6.txt) |
| **Bônus:** alerta por mensageiro | Telegram quando o modelo indica `sob_efeito`; [print do grupo](docs/evidencias/alerta-telegram.png) | `services/mq3mqtt/alerta.py` |
| Esquemáticos | esquemático, foto da montagem e do protótipo na caixa | `schematics/` |
| GitHub público e organizado | `README.md`, `docs/`, `applications/`, `esp32-esp8266/`, `schematics/`, como no modelo do enunciado; commits de vários integrantes | [github.com/henrique-gueiros/mq3-learning](https://github.com/henrique-gueiros/mq3-learning) |
| Relatório CSBC/ABNT2 | artigo no template SBC: introdução, metodologia, resultados, considerações finais e códigos em apêndice | [`docs/Projeto_Embarcados_Grupo15.pdf`](docs/Projeto_Embarcados_Grupo15.pdf) |

### Machine Learning

Documento de entrega de Machine Learning (PDF, 47 páginas): [`docs/relatorio/entrega-machine-learning.pdf`](docs/relatorio/entrega-machine-learning.pdf). A tabela completa, com como cada item foi verificado, está em [`ml/README.md`](ml/README.md#requisitos-e-como-cada-um-é-atendido).

| Entregável | Como o projeto atende | Onde |
| --- | --- | --- |
| Bootstrap dataset, aquisição, MQTT e persistência | sessões da equipe; ponte, simulador e firmware publicam; ingestor grava no Postgres | `applications/coleta/` |
| Pipeline no Airflow | DAG `dataset_para_treino`: ingerir, preparar, disponibilizar, treinar, testar; o modelo servido saiu dele em 03/12 | `ml/dags/`, [print](docs/evidencias/airflow-dag.jpg) |
| Notebook de EDA e preparação | análise do bootstrap dataset; limpeza, normalização, encoding e ausentes, cada um com o motivo | [`ml/EDA.md`](ml/EDA.md), `ml/notebooks/01_eda.ipynb`, [preparação](ml/README.md#preparação-dos-dados) |
| Baseline justificado no MLflow | `DummyClassifier` (sempre a classe mais comum): F1 0,497, o piso que todo modelo precisa passar | `ml/src/train.py`, [print do MLflow](docs/evidencias/mlflow-runs.jpg) |
| Três ou mais modelos comparados | KNN, árvore de decisão e floresta, cada um um run no MLflow; matriz de confusão, ROC, F1 por modelo, treino × validação e curva de aprendizado; análise crítica escrita | `ml/reports/figuras/`, [comparação](ml/README.md#comparação-dos-modelos-validação-cruzada-03122026) |
| Otimização de hiperparâmetros | Grid Search aninhado (estratégia, grades e o resultado de cada combinação), registrado no MLflow | [`ml/README.md`](ml/README.md#busca-de-hiperparâmetros), [print do run](docs/evidencias/mlflow-modelo-final.jpg) |
| Validação cruzada e generalização | k-fold por arquivo (um k-fold comum misturaria sopros do mesmo arquivo), com as duas classes em todo fold; desvio entre folds; treino × validação para sobreajuste; um arquivo de fora por vez | [`ml/README.md`](ml/README.md#validação-cruzada-e-generalização), `ml/reports/folds.csv` |
| Modelo integrado ao embarcado | servidor do modelo classifica as leituras que chegam pelo MQTT | `services/mq3mqtt/ao_vivo.py` |
| Docker Compose com um comando | broker, banco, ingestor, API, tela, modelo, alerta, Airflow e MLflow | `docker-compose.yml` |
| Dashboard com inferências | classe do modelo e alerta na aba Ao vivo; aba Modelo | `applications/frontend/` |
| Análise crítica e limites | por que a floresta, o que o teste mostra e o que o protótipo não faz (não mede mg/L, não bloqueia o carro) | [resultado do modelo servido](ml/README.md#resultado-do-modelo-servido), [notas do método](ml/README.md#notas-sobre-o-método) |

### Evidências

| Alerta no Telegram (03/12/2026) | Circuito |
| --- | --- |
| <img src="docs/evidencias/alerta-telegram.png" alt="Alertas no grupo do Telegram" width="260"> | <img src="schematics/esquematico-circuito.png" alt="Esquemático" width="420"> |

## Estrutura do repositório

```text
mq3-learning/
├── README.md               este arquivo
├── ARCHITECTURE.md         mapa do sistema: peças, contratos MQTT, banco, portas
├── docker-compose.yml      sobe tudo com um comando (local)
├── docker-compose.prod.yml demo na VM (soproseguro.com.br)
├── deploy/                 broker com senha, ACL e script de preparação da VM
├── esp32-esp8266/          firmware da ESP32 (PlatformIO, FreeRTOS)
├── schematics/             esquemático e foto da montagem
├── applications/
│   ├── coleta/             ponte serial, ingestor, simulador, importador
│   ├── db/                 esquema, views e migrações do PostgreSQL
│   ├── api/                API somente leitura (FastAPI)
│   ├── frontend/           tela React (ao vivo, análise, modelo)
│   └── mosquitto/          configuração do broker
├── services/               servidor do modelo (MQTT + HTTP) e alerta Telegram
├── ml/                     pipeline de ML, EDA, relatórios e DAG do Airflow
├── airflow/                imagem do Airflow
└── docs/                   requisitos, relatório, entregas, roadmap e guias
```

## Documentação

| Documento | Para quem | Conteúdo |
| --- | --- | --- |
| [`docs/embarcados.md`](docs/embarcados.md) | Sistemas Embarcados | hardware, firmware FreeRTOS, MQTT, IPv6, alerta |
| [`ml/README.md`](ml/README.md) | Machine Learning | dados, features, modelos, validação, MLflow, Airflow, resultados |
| [`ml/EDA.md`](ml/EDA.md) | Machine Learning | análise exploratória e decisões de preparação |
| [`docs/guia-de-teste.md`](docs/guia-de-teste.md) | quem vai testar | subir o sistema, testar sem placa, receber o alerta |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | quem mantém | contratos, banco, portas e serviços |
| [`applications/README.md`](applications/README.md) | coleta | dia de coleta, ponte, simulador, importação |
| [`applications/frontend/README.md`](applications/frontend/README.md) | tela | desenvolvimento, testes e organização |
| [`services/README.md`](services/README.md) | modelo ao vivo | servidor do modelo e alerta |
| [`esp32-esp8266/README.md`](esp32-esp8266/README.md) | firmware | configurar, gravar, testar |
| [`docs/roadmap.md`](docs/roadmap.md) | equipe | estado, decisões e próximas tarefas |

## Escopo e próximos passos

- **Enxaguante bucal (Listerine): fora do escopo da classificação.** É um caso muito específico e difícil de acontecer: só aparece se a pessoa soprar logo depois de usar enxaguante com álcool. O álcool que fica na boca é bem menor que o de quem bebeu e some em poucos minutos, então um alarme logo depois do enxaguante se resolve com **uma nova tentativa alguns minutos depois**. O único arquivo de enxaguante (coletado antes da decisão) segue no treino como `sem_efeito`, sem edição, e fora do teste. Testado sozinho, o modelo acerta 0 das 31 tentativas: limitação conhecida e medida. Detalhes em [`ml/README.md`](ml/README.md#enxaguante-bucal-listerine-fora-do-escopo-da-classificação) ([decisão de 03/12](docs/roadmap.md)).
- **Generalização.** Nos arquivos de bebida várias pessoas sopraram em sequência, todas com o mesmo código; os sopros sem álcool vieram de três pessoas. Treino e teste são separados por arquivo, então os números valem para sessões novas na mesma placa e nas mesmas condições. Detalhes em [Limitações e generalização](ml/README.md#limitações-e-generalização).
- **Recorte dos sopros.** Nos arquivos de bebida, o sopro é recortado por regra (PPM ≥ 0,6 ou umidade ≥ 60%); nos sopros sem álcool de 27/11, foi marcado durante a coleta.
- **Firmware.** Compila, passa nos testes de PC e foi testado na placa (Wi-Fi e MQTT). O IPv6 na placa depende de a rede anunciar um prefixo IPv6 (veja [`esp32-esp8266/README.md`](esp32-esp8266/README.md)).
- **Sensores.** O ADC da ESP32 satura perto de 3,1 V, o DHT11 responde em alguns segundos, e os sensores MQ dependem de aquecimento; o protocolo de coleta considera isso.
- **O streaming de teste** emenda trechos de arquivos diferentes. Ele serve para demonstrar a tela e o modelo; o desempenho está em [Resultados do modelo](#resultados-do-modelo).

## Ética e segurança

- Testes com álcool: supervisionados, em local ventilado, longe de chama e sem ninguém dirigindo.
- Coletar com pessoas que beberam exige Comitê de Ética e termo de consentimento. Participantes aparecem só como código anônimo (`p01`).
- Senhas e o token do Telegram ficam no `.env`, que não vai para o Git. No Compose local o Mosquitto aceita conexão sem senha (só na rede local da coleta); na VM, exige usuário e senha.

## Equipe

| Nome | Responsabilidade | GitHub |
| --- | --- | --- |
| Luis Felipe Perylo Benicio (representante) | decisões do projeto, dashboard e coleta de dados | [@LFPerylo](https://github.com/LFPerylo) |
| Henrique Wanderley Gueiros | dashboard, coleta de dados e deploy | [@henrique-gueiros](https://github.com/henrique-gueiros) |
| Felipe Barros de Carvalho | coleta de dados | [@fbclipe](https://github.com/fbclipe) |
| Artur Barros Dowsley | coleta de dados e circuito | [@Artur-Dowsley](https://github.com/Artur-Dowsley) |
| Samuel Lucas de Abreu Gouveia | circuito, documentação e coleta de dados | [@sam-abreu](https://github.com/sam-abreu) |

Professores: Bella Nunes e Jymmy Barreto (Projetos de Sistemas Embarcados), Diego Bezerra (Machine Learning) e Erick Simões (orientador de Projetos 6).
