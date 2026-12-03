# Protocolo de coleta: sopro sem álcool e enxaguante (27/11/2026)

**Objetivo:** dar ao modelo os dois casos que ele mais erra, os dois `sem_efeito`:
- **sopro de quem não bebeu**;
- **sopro depois de enxaguante com álcool**: hoje há um único arquivo, com 0% de acerto.

Nenhuma das coletas envolve bebida alcoólica.

## Passo 1: gravar o firmware de coleta na placa (uma vez)

**Por quê:** o firmware atual manda as leituras só pelo Wi-Fi. A ponte, que grava o CSV e marca os sopros, lê da **serial (USB)**. O firmware de coleta (versão `d61e301`, o mesmo de todas as coletas anteriores) manda as leituras pela serial.

**Por que numa segunda pasta (worktree):** ela guarda só a versão antiga do firmware, e o resto do repositório (tela, pipeline, ponte) continua na versão atual.

Num terminal, na **raiz do repositório**:

```bash
git worktree add ../mq3-firmware-coleta d61e301
```

Isso cria a pasta `../mq3-firmware-coleta`, ao lado do repositório, com a versão antiga. Depois, com a placa no USB:

```bash
cd ../mq3-firmware-coleta/esp32-esp8266
```

```bash
pio run -t upload
```

Quando terminar, **feche** qualquer monitor serial (`pio device monitor`): a porta aceita um programa por vez.

## Passo 2: preparar o computador (a cada dia de coleta)

Na raiz do repositório:

```bash
docker compose up -d
```

```bash
source applications/ml/.venv/bin/activate
```

Descubra a porta da placa:

```bash
ls /dev/cu.*
```

Ela aparece como algo parecido com `/dev/cu.usbserial-0001`. Use esse nome no lugar de `PORTA` nos comandos abaixo.

Ligue a placa e **espere 5 min** antes da primeira rodada (o MQ-3 precisa aquecer).

## Passo 3: regras de todas as rodadas

| Item | Como |
| --- | --- |
| Local | sempre o mesmo, ventilado, **sem** álcool, perfume ou álcool em gel por perto |
| Distância | **10 cm** da boca até o sensor, marcada (régua ou tampa) |
| Sopro | firme e contínuo por **~4 s**, de boca aberta, em direção ao sensor |
| Intervalo | **30 s** entre o fim de um sopro e o começo do próximo (a umidade precisa baixar) |
| Começo | **20 s** sem ninguém soprar antes do primeiro sopro |
| Marcação | **Enter** quando o sopro começa; digitar **f** e Enter quando termina. Uma pessoa sopra, outra marca |
| Participante | código anônimo (`p01`, `p02`...), sempre o mesmo para a mesma pessoa |

## Passo 4: rodada de sopro sem álcool (`clean`)

**Quem:** de 5 a 7 **pessoas diferentes**, que não beberam e não usaram enxaguante, perfume ou álcool em gel nas últimas horas.

**Para cada pessoa**, dentro da pasta `applications/` do repositório (troque `PORTA` e `p01`):

```bash
cd applications
```

```bash
python -m coleta.ponte --porta PORTA --caso clean --participante p01 --duracao 240
```

Depois de rodar o comando:
1. Esperem **20 s** sem soprar.
2. A pessoa faz **6 sopros**, com 30 s entre eles; a outra marca Enter no começo e `f` + Enter no fim de cada um.
3. A ponte encerra sozinha aos 240 s (4 min). Para encerrar antes, use Ctrl+C.

Próxima pessoa: rode o mesmo comando com `--participante p02`, e assim por diante.

## Passo 5: rodada de enxaguante (`mouthwash`) — cancelado em 03/12/2026

> **Cancelado.** A equipe decidiu não coletar enxaguante: o álcool que fica na boca é muito menor que o de quem bebeu, e um alarme falso se resolve com um novo sopro depois de alguns minutos. Detalhes em `docs/roadmap.md` ("Decisão de 03/12/2026"). O texto abaixo fica só como registro.

**Quem:** de 3 a 5 pessoas, sempre com o **mesmo enxaguante com álcool**. Anote a marca e o teor alcoólico.

**Para cada pessoa:**

```bash
python -m coleta.ponte --porta PORTA --caso mouthwash --participante p01 --duracao 420
```

1. Esperem **20 s** (a pessoa ainda **não** bochechou).
2. A pessoa bochecha **20 ml por 30 s** e cospe longe da placa.
3. Sopros marcados com Enter e `f`:
   - logo depois de cuspir;
   - 1 min depois do bochecho;
   - 2 min;
   - 4 min;
   - 6 min.
4. Entre os sopros, a pessoa fica longe do sensor.
5. A ponte encerra aos 420 s (7 min).

**Uma pessoa por vez.** Antes da próxima, deixem **5 min** de ar limpo (portas ou janelas abertas), para o cheiro de enxaguante sair.

## Passo 6: o que anotar (planilha à parte)

Para cada rodada:
- o nome do CSV que a ponte mostra no fim;
- participante, data, hora e local;
- temperatura e umidade aproximadas;
- marca e teor do enxaguante;
- imprevistos (sopro fraco, alguém passou perto, porta fechada).

**Não editem os CSVs nem o `attempts.csv`.** Se algo der errado, anotem na planilha.

## Passo 7: depois da coleta

Volte a placa ao firmware atual (de dentro do repositório):

```bash
cd esp32-esp8266
```

```bash
pio run -t upload
```

A pasta `../mq3-firmware-coleta` pode ficar para a próxima coleta. Para apagá-la: `git worktree remove ../mq3-firmware-coleta`.

Os CSVs já ficam em `ml/data/raw/sessions/`, as tentativas em `ml/data/raw/attempts.csv` e as leituras no banco. Avisem que eu rodo o DAG e a avaliação **deixando uma pessoa de fora por vez**. A produção só muda se o enxaguante e o sopro sem álcool melhorarem sem perder bebida.

## Quanto coletar

| Caso | Mínimo | Ideal | Tempo aproximado |
| --- | --- | --- | --- |
| Sopro sem álcool | 5 pessoas × 6 sopros | 7 pessoas | 4 min por pessoa |
| Enxaguante | 3 pessoas × 5 sopros | 5 pessoas | 12 min por pessoa (7 de rodada + 5 de ar limpo) |

O mínimo cabe em pouco mais de uma hora, contando o aquecimento.
