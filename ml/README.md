# Machine Learning — Sopro Seguro

Parte de Machine Learning do Sopro Seguro: dados, análise exploratória, pipeline no Airflow, treino com validação cruzada por grupo, MLflow e o modelo que a tela e o alerta usam. A visão geral está no [README do repositório](../README.md); a análise exploratória, em [EDA.md](EDA.md).

## Sumário

- [Requisitos e como cada um é atendido](#requisitos-e-como-cada-um-é-atendido)
- [O que o modelo prevê](#o-que-o-modelo-prevê)
- [Estado atual](#estado-atual)
- [Formato dos dados](#formato-dos-dados)
- [Features por sopro](#features-por-sopro)
- [Ambiente](#ambiente)
- [Como usar](#como-usar)
- [Modelos comparados](#modelos-comparados)
- [Busca de hiperparâmetros](#busca-de-hiperparâmetros)
- [Validação cruzada e generalização](#validação-cruzada-e-generalização)
- [Resultado do modelo servido](#resultado-do-modelo-servido)
- [MLflow](#mlflow)
- [Integração com o sistema](#integração-com-o-sistema)
- [Estrutura](#estrutura)
- [Limitações](#limitações)

## Requisitos e como cada um é atendido

Entregáveis da disciplina (planilha em `docs/`) e onde conferir cada um.

| Entregável | Como está implementado | Como foi verificado | Evidência |
| --- | --- | --- | --- |
| Bootstrap dataset, aquisição via MQTT e persistência | sessões gravadas pela placa da equipe (sem dataset da internet nem sintético); ponte, simulador e firmware publicam no MQTT; o ingestor grava no PostgreSQL | testes de `applications/coleta/tests/`; lote importado com `python -m coleta.lote` | [Formato dos dados](#formato-dos-dados) |
| Pipeline no Airflow | DAG `dataset_para_treino`: ingerir → preparar → disponibilizar → treinar → testar; a lógica fica em `src/pipeline.py` | `tests/test_pipeline.py`; DAG rodado em 02/12/2026 para o modelo servido | `dags/dataset_para_treino.py`, http://localhost:8088 |
| EDA e preparação dos dados | notebook com 9 seções e veredito factual em cada uma; preparação justificada (recorte de sopro, cópias, janelas, features) | figuras geradas do lote real | [EDA.md](EDA.md), `notebooks/01_eda.ipynb` |
| Baseline justificado e registrado no MLflow | `DummyClassifier` (classe mais comum): todo modelo útil precisa passar dele | run de referência no experimento `sopro-seguro` | [Modelos comparados](#modelos-comparados), http://localhost:5050 |
| Três ou mais modelos comparados, com visualizações | KNN (F1 0,878), árvore (0,874) e floresta (0,914) contra o baseline (0,497) na validação cruzada, no mesmo `Pipeline` e com as mesmas 17 features; F1 por modelo, treino × validação, matriz de confusão, ROC e curva de aprendizado | `tests/test_train.py`, `tests/test_figuras.py` | [tabela](#comparação-dos-modelos-validação-cruzada-03122026), `reports/figuras/` |
| Otimização de hiperparâmetros | `GridSearchCV` dentro de cada fold de treino; grades de vizinhos, profundidade, folha mínima e peso da classe | hiperparâmetros escolhidos por fold em `experiment.csv` (`chosen_params`) | [Busca de hiperparâmetros](#busca-de-hiperparâmetros) |
| Validação cruzada e generalização | por arquivo, aninhada, com as duas classes em todo fold (`divisor_por_grupo`); teste usado uma única vez; cada arquivo de fora; treino × validação para over/underfitting | `tests/test_avaliacao.py` (folds com as duas classes e grupos inteiros); `reports/folds.csv` | [Validação cruzada](#validação-cruzada-e-generalização) |
| Integração do modelo ao sistema embarcado | servidor do modelo lê as leituras do MQTT, classifica cada sopro e publica em `mq3/<placa>/resultado`; `POST /modelo/classificar` para a tela | streaming de teste com trechos reais: sem álcool 0,07, perfume 0,20, com álcool 0,79 | [Integração](#integração-com-o-sistema), [print](../docs/evidencias/tela-ao-vivo.png) |
| Docker Compose com um comando | `docker compose up -d --build` sobe broker, banco, ingestor, API, tela, modelo, alerta, Airflow e MLflow | subida local; demo na VM com `docker-compose.prod.yml` | `../docker-compose.yml` |
| Dashboard com as inferências | aba Ao vivo mostra a classe do modelo para cada sopro e o alerta; aba Modelo classifica sopros de exemplo | Vitest e Playwright; alerta no Telegram | [Ao vivo](../docs/evidencias/tela-ao-vivo.png), [Modelo](../docs/evidencias/tela-modelo.png), [alerta](../docs/evidencias/alerta-telegram.png) |

## O que o modelo prevê

Para cada **tentativa de sopro**, o modelo responde uma de duas classes:

| Classe | Significado |
| --- | --- |
| `sob_efeito` | A pessoa bebeu (`drink`) |
| `sem_efeito` | Não bebeu: ar limpo, sopro sem álcool, perfume, álcool em gel, borrifo ou enxaguante |

Perfume e álcool em gel entram na coleta para o modelo aprender a não marcar vapor no ambiente como motorista que bebeu. O modelo não mede mg/L e não é etilômetro: `sob_efeito` quer dizer "bebeu nas condições do experimento". O rótulo vem da condição anotada, nunca de um limiar de sensor.

## Estado atual

| Item | Situação |
| --- | --- |
| Coleta da equipe (sessões do firmware + `attempts.csv`), sem dataset da internet nem dados sintéticos | feita; 27/11 com sopros sem álcool |
| Análise exploratória (`notebooks/01_eda.ipynb`) | feita; resumo em [EDA.md](EDA.md) |
| Pipeline no Airflow (ingestão → preparação → disponibilização → treino → teste) | funcionando |
| Baseline + KNN, árvore e floresta, com Grid Search e validação cruzada aninhada por grupo | funcionando |
| MLflow (runs, métricas, figuras e modelo) | funcionando |
| Modelo servido (`models/sob_efeito.joblib`) | floresta, retreinada em 02/12/2026 |
| Servidor do modelo ao vivo, tela e alerta | funcionando |

## Formato dos dados

Os dados reais ficam em dois tipos de arquivo.

### Sessões — `data/raw/sessions/*.csv`

Os CSVs gravados pelo firmware (`leituras_<n>.csv`), copiados **sem alteração**. Cada arquivo é uma sessão: do ligar ao desligar (ou reiniciar) da placa, com uma leitura a cada ~1 s.

| Coluna | Uso no ML |
| --- | --- |
| `t_ms` | Tempo desde a partida da placa (obrigatório) |
| `mq3_raw` | Leitura bruta do MQ-3 (obrigatória) |
| `mq135_raw` | Leitura bruta do MQ-135 |
| `temperature_c`, `humidity_pct` | DHT11 (vazios nos primeiros segundos) |
| `amostra`, `ppm`, `mq135_mv`, `alcool` | **Não usadas.** `ppm` e `alcool` são calculados pelo firmware a partir do próprio MQ-3, com o ar da partida como referência; usá-los como rótulo ou feature misturaria a regra do firmware com o modelo. |

Como o firmware reinicia a numeração em cada placa, **renomeie o arquivo ao copiar**, para que o nome seja único: por exemplo `2026-11-04_henrique_leituras_3.csv`.

### Tentativas — `data/raw/attempts.csv`

Uma linha por sopro, preenchida por quem conduz o experimento (modelo em `templates/attempts_template.csv`). Uma sessão pode ter vários sopros.

Nos arquivos de bebida desta coleta (o nome tem "alcool", ou o lote aponta uma origem com "alcool"), o `prepare` reescreve as tentativas: três amostras seguidas são um sopro, e o trio fica de fora se algum PPM está vazio ou abaixo de 0,6. O PPM só descarta o trio; a classe continua sendo `drink` porque o arquivo já é de bebida. `ppm` não vira feature.

Nos outros arquivos, o mesmo `prepare` usa a umidade só para recortar. Hipótese desta coleta: 60% ou mais parece sopro (três amostras seguidas); abaixo disso, ou com umidade vazia, cada amostra é uma linha. Perfume, ar limpo, álcool na mão e enxaguante entram todos como `sem_efeito`. A umidade não decide se a pessoa bebeu. No `attempts.csv` que o `prepare` grava, a coluna `condition` fica só com `sem_efeito` ou `sob_efeito`.

| Coluna | Descrição |
| --- | --- |
| `attempt_id` | Identificador único do sopro (ex.: `p01-perfume-1`) |
| `session_file` | Nome do CSV da sessão em `data/raw/sessions/` |
| `participant_id` | Identificador anônimo da pessoa (ex.: `p01`) |
| `condition` | O que foi feito antes do sopro (tabela abaixo) |
| `blow_start_s` | Segundo da sessão em que o sopro começou (`t_ms / 1000`, visto no monitor serial) |
| `blow_end_s` | Opcional: segundo em que o sopro terminou (padrão: início + 5 s) |
| `reference_mg_l` | Opcional: leitura de um etilômetro de referência |
| `notes` | Opcional: observações |

O ML recorta de cada sessão os **15 s antes** do sopro (ambiente), o **sopro** e os **30 s depois** (pico e recuperação). Deixe pelo menos ~50 s entre dois sopros da mesma sessão; senão o `prepare` avisa que o "antes" de um pega o sopro do outro. Esses tempos ficam em `src/features.py`.

| `condition` | Classe |
| --- | --- |
| `clean` | `sem_efeito` |
| `perfume` | `sem_efeito` |
| `alcohol70_spray` | `sem_efeito` |
| `alcohol70_hands` | `sem_efeito` |
| `mouthwash` | `sem_efeito` (coleta encerrada em 03/12) |
| `drink` | `sob_efeito` |

O rótulo vem **da condição experimental**, nunca do valor dos sensores. Para acrescentar condições, edite `CONDITIONS` em `src/data_validation.py`.

## Features por sopro

Para cada sensor (MQ-3, MQ-135 e umidade; a temperatura é lida, mas não entra nas features): valor antes do sopro, pico, subida, tempo até o pico e tempo de recuperação. Também há a proporção entre as subidas do MQ-135 e do MQ-3 e o atraso entre o pico do MQ-3 e o de umidade. Os detalhes estão em `src/features.py`. Essas features são o ponto de partida e devem ser revistas na análise exploratória.

## Ambiente

```bash
cd ml
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest        # roda os testes
```

## Como usar

1. Copie os CSVs do firmware para `data/raw/sessions/` (com nome único) e cadastre cada sopro em `data/raw/attempts.csv`.
2. Rode, de dentro de `ml/`:

   ```bash
   python -m src.cli validate   # confere os arquivos e mostra quantas tentativas há por condição
   python -m src.cli all        # prepare + train
   ```

| Comando | O que faz | Gera |
| --- | --- | --- |
| `validate` | Confere sessões e tentativas e lista todos os problemas de uma vez | nada |
| `prepare` | Recorta cada sopro e separa treino e teste por arquivo inteiro, com a proporção real | `data/processed/*.csv`, `config/split.json` |
| `train` | Compara baseline, KNN, árvore e floresta e grava a floresta sem peso (decisão no 0,5) | `reports/experiment.csv`, `reports/final.json`, `models/sob_efeito.joblib` |
| `predict` | Classifica um sopro de uma sessão nova | previsões na tela ou em `--output` |
| `pipeline` | Ingestão do Postgres (com `--dsn`), preparação e disponibilização | `data/processed/disponivel.json` e os CSVs do `prepare` |

Opções úteis:

- `--group-by session_file`: separa por arquivo de sessão quando há poucos participantes (são precisos pelo menos 3 grupos no treino). Com um único `participant_id`, o `prepare` já faz isso;
- `--por-classe 40`: teto opcional de tentativas de cada classe. Sem o argumento, cada lado fica com o mínimo das duas classes naquele lado;
- `--select-by recall_sob_efeito`: ordena a comparação. O arquivo servido continua sendo a floresta sem peso;
- `python -m src.cli predict --session leituras_7.csv --blow-start-s 60 --model models/sob_efeito.joblib`.

Quando chegarem dados novos, basta rodar `all` de novo: quem já estava no teste continua no teste. Para refazer o sorteio do zero, apague `config/split.json`.

### Pipeline no Airflow

O passo a passo da interface está no [README do repositório](../README.md). Na raiz:

```bash
docker compose up -d --build   # o Airflow e o MLflow sobem junto com o resto
```

A interface fica em http://localhost:8088 (usuário `admin`; a senha sai de `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`). O DAG `dataset_para_treino` é manual. A ordem é ingerir, preparar, disponibilizar, treinar e testar. O resultado de cada caixa está na aba XCom. Com `MLFLOW_TRACKING_URI` definida no serviço do Airflow (no Compose, `http://mlflow:5000`), o treino e o teste também são registrados no MLflow (veja "MLflow" abaixo). O DAG não reescreve CSV de sessão e ignora rodada de simulador.

Sem a interface, de dentro de `ml/`, o comando abaixo faz só a ingestão, a preparação e o `disponivel.json`. O treino e o teste ficam no DAG, ou em `python -m src.cli train`:

```bash
python -m src.cli pipeline --dsn "$PG_DSN"   # sem --dsn, só prepara os CSVs que já estão em data/raw
```

## Modelos comparados

Todos com os três sensores juntos (`mq3+mq135+dht11`) e as mesmas 17 features, dentro de um `Pipeline` do scikit-learn (o mesmo na inferência).

| Modelo | Por quê |
| --- | --- |
| `baseline` (`DummyClassifier`, sempre a classe mais comum) | referência mínima: qualquer modelo útil precisa passar dele |
| KNN | vizinhos mais próximos, com padronização das features |
| Árvore de decisão | regras legíveis; a EDA viu a umidade separar bem no primeiro nó |
| Floresta aleatória | média de 100 árvores, probabilidades mais suaves e menos sobreajuste |

A regressão logística saiu porque a disciplina não a cobriu. A regra das subidas (`src/regra_subida.py`) fica no código, fora da produção. A escolha da floresta está explicada em [`reports/justificativa_modelo.md`](reports/justificativa_modelo.md) e [`reports/modelo_producao.md`](reports/modelo_producao.md).

## Busca de hiperparâmetros

Grid Search (`GridSearchCV`) **dentro** de cada fold de treino, com `GroupKFold`: os hiperparâmetros nunca veem o fold de validação nem o teste. Grades em `src/train.py` (`model_specs`):

| Modelo | Grade |
| --- | --- |
| KNN | `n_neighbors` ∈ {5, 15, 31}; `weights` ∈ {uniform, distance} |
| Árvore | `max_depth` ∈ {2, 3, 5, None}; `min_samples_leaf` ∈ {1, 3}; `class_weight` ∈ {None, 1:2, 1:4, balanced} |
| Floresta | `max_depth` ∈ {3, None}; `min_samples_leaf` ∈ {1, 3}; `class_weight` ∈ {None, 1:2, 1:4, balanced} |

Escolhido para a floresta servida: `max_depth=3`, `min_samples_leaf=1`, `class_weight=None` (`reports/final.json`). Buscas anteriores ficam em [`reports/historico/`](reports/historico/).

## Validação cruzada e generalização

- **Separação por grupo.** Com um participante só, o grupo é o arquivo de sessão: cada CSV fica inteiro de um lado (`config/split.json`). `checar_sessoes_nos_grupos` recusa o treino se uma sessão aparece em dois grupos. Um k-fold comum misturaria sopros do mesmo arquivo e inflaria as métricas.
- **Validação cruzada aninhada, por arquivo, com as duas classes em todo fold.** O laço externo avalia em arquivos que o modelo não viu; o laço interno escolhe os hiperparâmetros só com os demais. Cada arquivo tem uma classe só, então o divisor (`divisor_por_grupo` em `src/train.py`) reparte os arquivos de cada classe entre os folds, um por fold e depois sempre no fold mais leve. Assim toda validação tem `sob_efeito` e `sem_efeito`. O número de folds é o número de arquivos da classe mais rara (`n_folds_possivel`): hoje, 4 arquivos de bebida no treino, 4 folds. Métricas por fold, com quantas tentativas de cada classe havia na validação, em `reports/folds.csv`; média e desvio (`*_std`) em `reports/experiment.csv`.
- **Teste final** usado uma única vez, no modelo escolhido, com a proporção real das classes.
- **Cada arquivo de fora** (leave-one-file-out): cada arquivo é testado por uma floresta treinada nos outros (`reports/producao_por_arquivo*.csv`).
- **Over/underfitting:** `f1_macro_treino` × `f1_macro` por fold, nas figuras `treino_vs_validacao.png` e `curva_aprendizado.png`.

### Comparação dos modelos (validação cruzada, 03/12/2026)

Treino: 9.457 tentativas em 12 arquivos (128 `sob_efeito` em 4 arquivos de bebida). Quatro folds externos; cada validação teve as duas classes (`reports/folds.csv`). Valores = previsões de todos os folds juntas; ± = desvio entre folds.

| Modelo | F1 macro | Acurácia balanceada | Recall `sob_efeito` | Precisão `sob_efeito` | Acerto `sem_efeito` | ROC AUC | F1 macro no treino |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline (classe mais comum) | 0,497 ± 0,029 | 0,500 | 0,000 | — | 1,000 | 0,500 | 0,494 |
| KNN | 0,878 ± 0,091 | 0,965 ± 0,060 | 0,938 | 0,638 | 0,993 | 0,996 | 0,968 |
| Árvore de decisão | 0,874 ± 0,156 | 0,973 ± 0,093 | 0,953 | 0,622 | 0,992 | 0,953 | 0,994 |
| **Floresta aleatória** | **0,914 ± 0,077** | **0,986 ± 0,049** | **0,977** | **0,723** | **0,995** | **0,999** | 0,990 |

Leitura dos números (fatos, não interpretação):

- Os três modelos passam do baseline em todas as métricas; o baseline nunca detecta bebida.
- A floresta tem o maior F1 macro e o menor desvio entre folds; é o modelo servido.
- A árvore tem o maior desvio (0,156): no fold de `leituras_bebida1.csv` a precisão de `sob_efeito` caiu para 0,358.
- Treino ≈0,99 contra validação ≈0,87–0,91: há diferença entre treino e validação, maior na árvore (`treino_vs_validacao.png`).
- A precisão de `sob_efeito` (0,62–0,72) reflete a proporção: há 73 tentativas `sem_efeito` para cada `sob_efeito` no treino.

### Por que a validação era `GroupKFold` e deixou de ser (03/12/2026)

A comparação de 02/12 usava `GroupKFold`. Como cada arquivo tem uma classe só, os 5 folds de validação saíram com uma classe cada: três só com `sem_efeito` (F1 macro 0,5 mesmo acertando tudo) e dois só com `sob_efeito`. A média ficou em ≈0,49 para baseline, KNN, árvore e floresta, e a tabela não comparava nada. O `StratifiedGroupKFold`, tentado em seguida, ainda deixou um fold sem nenhum arquivo de bebida. O divisor próprio garante as duas classes, e um teste (`tests/test_avaliacao.py`) usa os tamanhos reais dos arquivos para conferir isso. O modelo servido e o teste final não mudaram.

Para refazer só a comparação, de dentro de `ml/` (não usa o teste e não regrava `models/sob_efeito.joblib` nem `final.json`):

```bash
MLFLOW_TRACKING_URI=http://localhost:5050 python -m src.cli train --so-comparacao
```

![F1 por modelo](reports/figuras/f1_por_modelo.png)

![Treino × validação](reports/figuras/treino_vs_validacao.png)

![Curva de aprendizado](reports/figuras/curva_aprendizado.png)

## Resultado do modelo servido

Floresta (100 árvores, profundidade 3, sem peso), decisão no 0,5 padrão, scikit-learn 1.6.1. Retreinada em 02/12/2026 pelo DAG. Treino com 9.457 tentativas; teste com 3.261 (3.143 `sem_efeito`, 118 `sob_efeito`), de arquivos que o treino não viu (`reports/final.json`):

| Métrica (teste) | Valor |
| --- | ---: |
| F1 macro | 0,917 |
| Acurácia balanceada | 0,900 |
| Recall `sob_efeito` | 0,805 (95/118) |
| Precisão `sob_efeito` | 0,880 |
| Acerto `sem_efeito` | 0,996 (3.130/3.143) |
| ROC AUC | 0,977 |

Matriz de confusão (linhas = real, colunas = previsto):

| | prev. `sem_efeito` | prev. `sob_efeito` |
| --- | ---: | ---: |
| real `sem_efeito` | 3.130 | 13 |
| real `sob_efeito` | 23 | 95 |

Cada arquivo de fora (02/12): acurácia balanceada 0,937, recall `sob_efeito` 0,878, precisão 0,824.

![Matriz de confusão](reports/figuras/matriz_confusao.png)

![Curva ROC](reports/figuras/roc.png)

São resultados de **um participante** e poucos arquivos de bebida: não generalizam para outras pessoas sem nova coleta.

## MLflow

`src/rastreio.py` só age quando `MLFLOW_TRACKING_URI` está definida; sem ela nada muda. Para testar sem servidor:

```bash
MLFLOW_TRACKING_URI=file:./mlruns python -m src.cli train
mlflow ui --backend-store-uri ./mlruns   # http://localhost:5000 (mlflow ui local, sem Compose)
```

No Docker Compose (serviço `mlflow`, mantido fora desta pasta) a URI dentro da rede é `http://mlflow:5000`, definida no serviço do Airflow, e a interface no host fica em http://localhost:5050 (a 5000 do macOS é do AirPlay); a DAG não precisa de mais nada. O experimento `sopro-seguro` ganha:

- um run pai `comparacao_de_modelos` com `experiment.csv`, `folds.csv` e as figuras de comparação como artifacts, e um run filho por (conjunto de sensores × modelo) com os params `sensor_set`, `model`, `chosen_params` e todas as métricas, inclusive `*_std`, `f1_macro_treino` e `roc_auc` (o baseline é o run de referência);
- um run `modelo_final` com o modelo (`model/`), as métricas de teste com prefixo `teste_`, `cv_score` e as figuras de matriz de confusão e ROC.

No ambiente local (`ml/requirements.txt`) a dependência é `mlflow-skinny>=2.17,<3`: o pacote completo puxa o pyarrow, que não compila no Python 3.14. No Airflow (`airflow/requirements.txt`) fica `mlflow>=2.17,<3` (imagem Python 3.12, com pyarrow). As duas séries batem com o servidor MLflow 2.17.2 do Compose e com o `scikit-learn==1.6.1`. O `airflow/Dockerfile` reinstala o scikit-learn depois, o que mantém a versão do modelo.

## Integração com o sistema

![Aba Modelo: sopro de bebida classificado como sob efeito (85,7%)](../docs/evidencias/tela-modelo.png)

- **Ao vivo:** `services/mq3mqtt/ao_vivo.py` carrega `models/sob_efeito.joblib` e classifica cada sopro marcado (ou uma janela deslizante, com a placa sozinha) com o mesmo `predict` daqui. Publica em `mq3/<placa>/resultado`; a tela mostra a classe e o serviço `alerta` manda o Telegram.
- **Sob demanda:** `POST /modelo/classificar` (porta 8010; pela tela, `/modelo/`) recebe as leituras de um sopro e devolve a classe e as probabilidades. É o que o streaming de teste e a aba Modelo usam.
- O `.joblib` servido está no repositório. Depois de retreinar, faça commit dele de novo; sem o arquivo, o servidor responde `sem_modelo`.

## Estrutura

```text
ml/
├── config/split.json         # Criado pelo 'prepare': quem é de treino e quem é de teste
├── data/
│   ├── raw/                  # Sessões e tentativas. CSV de sessão existente não é reescrito
│   │   ├── sessions/*.csv    # CSVs do firmware
│   │   └── attempts.csv      # Um sopro por linha
│   └── processed/            # features_all.csv, train.csv, test.csv, disponivel.json
├── models/                   # Modelos treinados (.joblib + .json)
├── reports/                  # experiment.csv, folds.csv, final.json e figuras/*.png
├── notebooks/                # Análise exploratória
├── dags/                     # DAG do Airflow; a lógica fica em src/pipeline.py
├── src/
│   ├── cli.py                # Linha de comando
│   ├── pipeline.py           # Ingestão, preparação e disponibilização
│   ├── data_validation.py    # Esquema, condições e validação
│   ├── data_io.py            # Leitura e gravação de CSVs
│   ├── features.py           # Features por sopro e conjuntos de sensores
│   ├── splitting.py          # Separação treino/teste por participante ou sessão
│   ├── train.py              # Modelos, validação cruzada aninhada (por fold) e modelo final
│   ├── figuras.py            # Matriz de confusão, ROC, barras por modelo, curva de aprendizado
│   ├── rastreio.py           # Registro no MLflow (só com MLFLOW_TRACKING_URI)
│   ├── inference.py          # Previsão para tentativas novas
│   └── paths.py              # Caminhos padrão
├── templates/                # Cabeçalho do attempts.csv
├── tests/                    # Testes automatizados (pytest)
├── requirements.txt
└── pytest.ini
```

O conteúdo de `data/` não é versionado no Git (veja `.gitignore`). Em `models/`, só o modelo servido (`sob_efeito.joblib` e `.json`) é versionado. `config/` e `reports/` são versionados, para que toda a equipe use a mesma separação e veja os mesmos resultados.

## Limitações

- Um participante só e poucos arquivos de bebida: as métricas variam muito e não valem para outras pessoas.
- Os sopros de bebida e de perfume em `attempts.csv` são recortados por regra (3 amostras com PPM ≥ 0,6 ou umidade ≥ 60%); só os sopros sem álcool de 27/11 foram marcados ao vivo.
- A umidade separa quase sozinha "soprou" de "não soprou" (ver [EDA](EDA.md)); os sopros sem álcool entraram para o modelo não depender só disso.
- Os sensores MQ variam com temperatura, umidade, aquecimento e alimentação (mudança de 10/11).
- Coletar com pessoas que beberam exige Comitê de Ética e termo de consentimento. Testes com álcool: supervisionados, ventilados, longe de chama, sem ninguém dirigindo.
