# Revisão dos requisitos

Revisão de 25/11/2026 sobre a `main` em `ae7ea25`, atualizada em 03/12/2026 (testes, IPv6, alerta, firmware na placa, EDA e pente fino de ML). Cada item foi comparado com os três documentos de `docs/`:

- `Projeto-Embarcados_CesarSchool-CSBC.pdf` (Sistemas Embarcados);
- `Entregáveis 6ºP - Projeto 2026.2.xlsx` (Machine Learning);
- `decisoes_projeto_ml.pdf` (decisões de ML; as classes valem as duas do `AGENTS.md`).

Legenda:
- ✅ atende;
- ⚠️ atende em parte (o que falta está no plano `docs/superpowers/plans/2026-11-25-pendencias-finais.md`);
- ❌ não atende;
- 👥 depende da equipe (não é código).

## Estado dos testes na `main`

| Suíte | Resultado | Observação |
| --- | --- | --- |
| `ml/` | 138 passam (03/12) | |
| `applications/` (com Postgres) | 133 passam (03/12) | |
| `services/` | 35 passam, 3 pulados (03/12) | o `.venv` local agora tem scikit-learn 1.6.1, a mesma versão do modelo |
| Front (`npm test`) | 243 passam; e2e 6 de 6 (03/12) | |
| Firmware `pio run` | compila (03/12) | as cópias do Finder foram removidas do checkout local |
| Firmware `pio test -e native` | 14 de 14 (03/12) | |

## Sistemas Embarcados

| Requisito | Situação | Onde |
| --- | --- | --- |
| ESP32 com sensores | ✅ MQ-3 (GPIO 34), MQ-135 (35), DHT11 (4) | `esp32-esp8266/src/sensores.cpp` |
| Wi-Fi + MQTT saindo da ESP32 | ✅ publica `rodada` (retida), `leituras` e `status` (last will) | `esp32-esp8266/src/rede.cpp` |
| Firmware com FreeRTOS | ✅ tarefas criadas com `xTaskCreatePinnedToCore`, filas entre elas, `vTaskDelayUntil` | `esp32-esp8266/src/main.cpp`, `include/filas.h` |
| Broker MQTT (Mosquitto) | ✅ | `applications/mosquitto/`, `docker-compose.yml` |
| Aplicação web + banco | ✅ API somente leitura, Postgres e tela React | `applications/api`, `applications/db`, `applications/frontend` |
| Dashboard em tempo real (15 pts) | ✅ aba Ao vivo por WebSocket; análise pela API | `applications/frontend/src/aovivo` |
| Funcionamento: MQTT, coleta, dashboard (20 pts) | ✅ com a ponte e o simulador, e com a placa sozinha pelo **modelo contínuo** (janela deslizante, 25/11) | `services/mq3mqtt/ao_vivo.py` |
| IPv6 (bônus) | ✅ rede do compose com IPv6 e Mosquitto em `[::]`; coleta de ponta a ponta por IPv6 verificada em 03/12 (simulador → broker → ingestor → Postgres); a placa chama `WiFi.enableIpV6()`, não testada em rede IPv6 | `docs/evidencias/coleta-ipv6.txt` |
| Alerta por e-mail ou mensageiro (bônus) | ✅ Telegram, testado em 03/12 | `services/mq3mqtt/alerta.py`, `docs/evidencias/alerta-telegram.png` |
| Firmware testado na placa | ✅ Wi-Fi e MQTT com o firmware FreeRTOS testados na placa pela equipe | `docs/embarcados.md#estado-de-teste` |
| Repositório: README, `docs/`, `applications/`, `esp32-esp8266/`, `schematics/` | ✅ estrutura e README com "Como testar cada coisa" | `README.md` |
| GitHub: commits colaborativos | ✅ commits de cinco integrantes (LFPerylo, henrique-gueiros, Artur-Dowsley, sam-abreu, Felipe Barros); 6 commits saíram pelo agente do Cursor, usado pela equipe como ferramenta | `git shortlog -sn` |
| `schematics/` | ✅ esquemático e foto; o diário de progresso foi para `docs/relatorio/diario-progresso.md` e o checkpoint para `docs/entregas/` | |
| Relatório CSBC/ABNT2 em PDF (`Projeto_Embarcados_GrupoX.pdf`), até 03/12 | ✅ no template SBC, com declaração de uso de IA (só revisão do texto) | [`Projeto_Embarcados_Grupo15.pdf`](Projeto_Embarcados_Grupo15.pdf) |
| Apresentação na Mostra (12/12) | 👥 | |

## Machine Learning

Pente fino de 03/12/2026, lendo cada entregável da planilha como um avaliador lê: o que o texto pede, onde está e qual é a prova.

| Entregável (planilha) | Situação | Prova |
| --- | --- | --- |
| 1. Bootstrap dataset, aquisição (embarcado físico ou simulado), MQTT e persistência | ✅ sessões da placa da equipe; firmware, ponte e simulador publicam no MQTT; ingestor grava no Postgres | `applications/dados/lote-2026-11.csv`, `applications/coleta/`, [log IPv6](evidencias/coleta-ipv6.txt) |
| 2. Pipeline no Airflow (ingestão, preparação, disponibilização) | ✅ DAG `dataset_para_treino` com 5 tarefas; o modelo servido saiu dele em 03/12 | `ml/dags/`, [print](evidencias/airflow-dag.jpg) |
| 2. Notebook de EDA, preparação (limpeza, normalização, encoding, ausentes) e justificativas | ✅ notebook com 9 seções; tabela de preparação com uma linha por etapa e o motivo | `ml/notebooks/01_eda.ipynb`, [`ml/README.md`](../ml/README.md#preparação-dos-dados) |
| 3. Baseline justificado, métricas de validação, MLflow | ✅ `DummyClassifier` (F1 0,497), run de referência | [print](evidencias/mlflow-runs.jpg) |
| 4. ≥3 modelos, visualizações, análise crítica, MLflow | ✅ KNN, árvore e floresta, um run filho cada; matriz de confusão, ROC, F1, treino × validação, curva de aprendizado | `ml/reports/figuras/`, [comparação](../ml/README.md#comparação-dos-modelos-validação-cruzada-03122026) |
| 5. Otimização de hiperparâmetros: estratégia, parâmetros, resultados, MLflow | ✅ Grid Search aninhado; resultado de cada combinação no `final.json` (`grade`) e no MLflow (`busca_hiperparametros.json`) | [`ml/README.md`](../ml/README.md#busca-de-hiperparâmetros), [print](evidencias/mlflow-modelo-final.jpg) |
| 6. Validação cruzada, estabilidade, over/underfitting, generalização | ✅ k-fold por arquivo com as duas classes em todo fold; desvio entre folds; treino × validação; um arquivo de fora | `ml/reports/folds.csv`, `treino_vs_validacao.png` |
| 7. Modelo integrado, consumindo dados do embarcado ou simulador | ✅ servidor do modelo assina o MQTT, classifica e publica `resultado` | `services/mq3mqtt/ao_vivo.py`, [print](evidencias/tela-ao-vivo.png) |
| 8. Docker Compose com um comando | ✅ 9 serviços, incluindo Airflow e MLflow | `docker-compose.yml` |
| 9. Dashboard com indicadores, inferências e monitoramento | ✅ aba Ao vivo (status da placa, classe, alerta), análise e aba Modelo | `applications/frontend/`, [print](evidencias/tela-analise.png) |
| 10. Apresentação integrada, decisões e limitações | 👥 a equipe apresenta; limitações escritas no README (escopo, enxaguante) | [`README.md`](../README.md#escopo-e-próximos-passos) |

### Corrigido no pente fino de 03/12

- **Modelo servido retreinado com a validação corrigida.** A escolha de 02/12 usava folds com uma classe só (`cv_score` 0,49). Retreinado pelo DAG: `cv_score` 0,914; teste F1 0,920, recall de `sob_efeito` 0,814 (96/118), AUC 0,985.
- **Busca de hiperparâmetros com o resultado de cada combinação**, não só a escolhida, no `final.json` e no MLflow.
- **Prints do Airflow e do MLflow** em `docs/evidencias/`.
- **Preparação dos dados** com os nomes do enunciado.
- **Enxaguante** declarado fora do escopo da classificação, com o erro medido.

### Regras do `decisoes_projeto_ml.pdf` e do `AGENTS.md`

| Regra | Situação |
| --- | --- |
| Só dados da equipe, sem dados sintéticos | ✅ as leituras copiadas no fim dos CSVs de álcool contam uma vez (`ml/src/copias.py`) |
| CSV de sessão nunca editado | ✅ |
| Treino e teste separados por arquivo; teste fora de toda escolha | ✅ `ml/config/split.json` por `session_file`; os hiperparâmetros saem só do treino |
| Recall de `sob_efeito` como prioridade | ✅ em todas as tabelas |
| Não afirmar embriaguez nem mg/L | ✅ na tela e no alerta |
| Rótulo vem da condição anotada, não de limiar | ✅ |
| Um só ambiente com scikit-learn 1.6.1 | ✅ |
| Ética da coleta com bebida | 👥 registro da equipe |

### Relatórios antigos em `ml/reports/historico/`

Ficam só como registro do caminho. Os `grid_search_*` anteriores à limpeza usam as leituras copiadas no "teste" e não valem como resultado; os números válidos são os de `final.json`, `experiment.csv` e `folds.csv`.

## Conclusão

Os dez entregáveis de ML e os requisitos de Sistemas Embarcados estão implementados, testados e com prova no repositório. O que fica com a equipe: apresentação e o registro de ética da coleta com bebida.
