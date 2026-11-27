# Protocolo de coleta: sopro sem álcool e enxaguante (27/11/2026)

**Objetivo:** dar ao modelo os dois casos que ele mais erra:
- **sopro de quem não bebeu**: hoje há um arquivo, com 77% de acerto;
- **enxaguante com álcool**: hoje há um arquivo, com 0% de acerto.

Os dois são `sem_efeito`. Nenhuma das coletas envolve bebida alcoólica.

## 0. Antes de começar (uma vez)

**O firmware atual não grava as leituras na serial**, e a ponte precisa disso para salvar o CSV e marcar os sopros. Para a coleta, grave na placa o firmware de coleta (o mesmo usado em todas as coletas anteriores, versão `d61e301`) sem mexer no seu checkout:

```bash
git worktree add ../mq3-firmware-coleta d61e301
cd ../mq3-firmware-coleta/esp32-esp8266 && pio run -t upload
```

Depois da coleta, volte ao firmware atual (de dentro do repositório):

```bash
cd esp32-esp8266 && pio run -t upload
```

Mais:
- `docker compose up -d` na raiz do repositório;
- `source applications/ml/.venv/bin/activate`;
- descubra a porta da placa com `ls /dev/cu.*` e feche qualquer monitor serial aberto.

## 1. Condições fixas (valem para todas as rodadas)

| Item | Como |
| --- | --- |
| Local | sempre o mesmo, ventilado, **sem** álcool, perfume ou álcool em gel por perto. De preferência o carro, com as portas abertas entre as rodadas |
| Aquecimento | ligar a placa e esperar **5 min** antes da primeira rodada do dia (o MQ-3 precisa aquecer) |
| Distância | **10 cm** da boca até o sensor, marcada (régua ou tampa). Sempre a mesma |
| Sopro | **contínuo e firme por ~4 s**, de boca aberta (expirar), em direção ao sensor |
| Intervalo | **60 s entre um sopro e o próximo**, para o sensor voltar à base e a janela de 15 s antes e 30 s depois não se misturar |
| Começo da rodada | **30 s de ar parado** antes do primeiro sopro, sem ninguém soprando |
| Marcação | **Enter** no instante em que o sopro começa; **f** + Enter quando termina. Uma pessoa sopra; outra marca |
| Participante | código anônimo (`p01`, `p02`...), sempre o mesmo para a mesma pessoa. Guarde a correspondência fora do repositório |
| Segurança | ninguém dirige durante ou logo depois; enxaguante sem engolir |

## 2. Rodada A: sopro sem álcool (`clean`)

**Quem:** de 5 a 7 **pessoas diferentes**, que não beberam nem usaram enxaguante, perfume ou álcool em gel nas últimas horas.

**Por pessoa, uma rodada de ~7 min:**

```bash
cd applications
python -m coleta.ponte --porta /dev/cu.usbserial-0001 --caso clean --participante p01 --duracao 420
```

1. 30 s de ar parado.
2. **6 sopros**, com 60 s entre eles:
   - sopros 1 a 4: sopro firme por ~4 s;
   - sopros 5 e 6: **falar** perto do sensor por ~4 s (contar de 1 a 10). É o caso da conversa.
3. A ponte encerra sozinha aos 420 s.

Se possível, coletem em **dois dias diferentes** ou em horários diferentes (umidade do ar diferente).

## 3. Rodada B: enxaguante (`mouthwash`)

**Quem:** de 3 a 5 pessoas diferentes, de preferência algumas das que fizeram a rodada A. Usem sempre **o mesmo enxaguante com álcool** (anote a marca e o teor alcoólico).

**Por pessoa, uma rodada de ~12 min:**

```bash
python -m coleta.ponte --porta /dev/cu.usbserial-0001 --caso mouthwash --participante p01 --duracao 720
```

1. 30 s de ar parado (a pessoa ainda **não** bochechou).
2. Bochechar **20 ml por 30 s** e cuspir (longe da placa).
3. Sopros, marcando cada um com Enter e f:
   - logo depois de cuspir (~30 s);
   - 1 min depois do bochecho;
   - 2 min;
   - 5 min;
   - 10 min.
4. Entre os sopros, a pessoa fica longe do sensor e não fala perto dele.

Assim o modelo vê o enxaguante forte (logo depois) e o fraco (minutos depois), que é como ele aparece no carro.

**Só uma pessoa por vez** no enxaguante, e **10 min de ar limpo** antes da próxima (a placa precisa voltar à base; abram as portas).

## 4. O que anotar (planilha à parte, fora do CSV)

Para cada rodada:
- nome do CSV gerado (`ml/data/raw/sessions/...`);
- participante, data e hora, local;
- temperatura e umidade aproximadas do ar;
- marca e teor do enxaguante;
- qualquer imprevisto (sopro fraco, alguém passou perto, porta fechada).

**Não editem os CSVs gerados nem o `attempts.csv`.** Se algo deu errado, anotem na planilha; eu ajusto no pipeline.

## 5. Quanto coletar

| Caso | Mínimo | Ideal |
| --- | --- | --- |
| Sopro sem álcool (`clean`) | 5 pessoas × 6 sopros = 30 | 7 pessoas, 2 dias |
| Enxaguante (`mouthwash`) | 3 pessoas × 5 sopros = 15 | 5 pessoas |

Se sobrar tempo, o mais útil em seguida é **álcool 70% no ambiente sem sopro** (`--caso alcohol70_spray` e `alcohol70_hands`): 2 rodadas de cada, borrifando a 30 cm e a 1 m do sensor, ou passando álcool nas mãos perto dele, com a mesma marcação de Enter e f.

## 6. Depois da coleta (comigo)

1. Os CSVs e as linhas do `attempts.csv` já ficam em `ml/data/raw/` (a ponte grava) e no banco (pelo MQTT).
2. Eu rodo o DAG e a avaliação **deixando um participante de fora**. Com várias pessoas, essa é a avaliação mais confiável, porque nenhuma pessoa testada foi vista no treino.
3. A produção só muda se o enxaguante e a conversa melhorarem sem perder bebida.
