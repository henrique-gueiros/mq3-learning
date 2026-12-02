# Modelo de produção (26/11/2026)

## O que mudou e por quê

As métricas pioraram depois de três mudanças que, juntas, deixaram o treino quase sem dados reais:

1. **As cópias no fim dos CSVs de álcool** repetem os mesmos sopros (`leituras_11_alcool.csv`: 1.105 linhas, só 81 diferentes). Elas não trazem informação nova. Numa validação, a cópia de um sopro do treino aparece no teste como acerto.
2. **A regra de "uma tentativa por janela"** (`selecionar_sem_sobreposicao`, de `c1edba8`) só aceitava a próxima tentativa do mesmo arquivo depois de 45 s. Ela reduziu 377 sopros reais de bebida a 30, e o treino a 28 tentativas. A regra não protegia contra nada: o arquivo inteiro já fica de um lado e o `GroupKFold` agrupa por arquivo, então janelas sobrepostas do mesmo arquivo nunca caem em lados diferentes.
3. **O limiar escolhido no treino** (`64e550b`) só dava bom resultado com as cópias. Com dados reais, caía para 0,19 e marcava metade do ar parado do teste como bebida.

**O que a produção faz agora** (código em `src/copias.py`, `src/sopros_bebida.py`, `src/bateria.py`, `src/pipeline.py` e `src/train.py`):
- **cópias fora:** a leitura que repete todos os valores de sensor de uma anterior do mesmo arquivo conta uma vez;
- **dados reais que estavam excluídos entram:** `leituras_bebida1/2/3` (bebida), `leituras_conversa1` (sopro sem bebida), `leituras_listerine` (enxaguante), `leituras_perfume` e `leituras_ambiente`. Nas bebidas em que o PPM do firmware nunca passa de 0,6, o sopro é recortado pela umidade (3 amostras ≥ 60%). O rótulo continua vindo da condição anotada;
- **todas as tentativas:** a regra de janela está desligada;
- **teste com a proporção real:** cada arquivo inteiro de um lado, sem equilibrar (`separar_por_arquivo`). Com `--por-classe`, a bateria equilibrada antiga ainda funciona;
- **modelo:** floresta, com MQ-3, MQ-135 e DHT11, sem `class_weight`, decidindo no 0,5 padrão. Sem limiar.

## Resultado

### Teste final (`final.json`)

9 arquivos que o treino não viu, com a proporção real: 3.140 tentativas sem efeito e 171 sob efeito.

| | Antes (limiar 0,19) | Agora |
| --- | ---: | ---: |
| Recall sob efeito | 1,000 | **0,977** (167/171) |
| Acerto sem efeito | 0,524 | **0,948** (2.977/3.140) |
| Acurácia balanceada | 0,762 | **0,962** |
| F1 macro | 0,437 | **0,820** |
| ROC AUC | 0,996 | 0,996 |

A precisão de sob efeito (0,506) reflete a proporção do teste: há 18 tentativas sem efeito para cada uma sob efeito.

### Cada arquivo de fora (`opcoes_1_2*.csv`)

São 19 arquivos; cada um é testado com a floresta treinada nos outros 18.

| | Opção 1 (produção) | Opção 2 (+3 variações de cada sopro real, só no treino) |
| --- | ---: | ---: |
| Recall sob efeito | 0,842 | 0,909 |
| Precisão sob efeito | **0,832** | 0,503 |
| F1 macro | **0,917** | 0,817 |
| Média por arquivo | 0,877 | 0,891 |
| Bebidas (7 arquivos) | 0,57–1,00 | 0,65–1,00 |
| Perfumes (2) | 1,00 | 1,00 |
| Ar limpo e ambiente (10) | 0,99–1,00 | 0,86–1,00 |
| Conversa (sopro sem bebida) | 0,75 | 0,77 |
| Enxaguante | 0,00 | 0,00 |

**A opção 2 não vai para a produção.** Ela pega mais bebida, mas dobra os alarmes falsos e não melhora a conversa nem o enxaguante. O código está em `src/aumento.py` e no parâmetro `aumento` de `src/por_arquivo.py`, só para experimento.

## Limites

- **Enxaguante: 0%.** Há um único arquivo; quando ele é testado, o treino não tem enxaguante. A subida do MQ-3 dele (mediana 28) é bem menor que a das bebidas (52 a 342), mas a umidade e o MQ-135 se parecem com as de um sopro de bebida.
- **Conversa: 75%.** Há um arquivo curto. O MQ-3 também sobe com o hálito sem álcool (mediana 80), na faixa das bebidas fracas.
- **Bebidas `11_alcool` e `11_alcool2`: 57–62%,** com sopros fracos e o sensor já alto antes do sopro.
- Um participante e poucos dias: os números são de protótipo.

## Balancear ou não (26/11)

Mesmo teste do `final.json` (9 arquivos fora do treino). O treino balanceado tem 161 `sem_efeito` e 159 `sob_efeito`; os `sem_efeito` são espalhados entre os arquivos e espaçados no tempo. O teste balanceado tem 170 contra 171, escolhidos do mesmo jeito. Tabela em `balanceamento_treino_teste.csv`.

| Treino | Teste | F1 macro | Acurácia balanceada | Recall sob efeito | Precisão sob efeito | Acerto sem efeito | Alarmes falsos | Bebidas perdidas |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **real (produção)** | real (3.311) | 0,820 | **0,962** | 0,977 | 0,506 | **0,948** | 163 | 4 |
| **real (produção)** | balanceado (341) | 0,962 | **0,962** | 0,977 | 0,949 | **0,947** | 9 | 4 |
| balanceado | real (3.311) | 0,406 | 0,731 | 0,988 | 0,093 | 0,474 | 1.653 | 2 |
| balanceado | balanceado (341) | 0,696 | 0,718 | 0,988 | 0,643 | 0,447 | 94 | 2 |

- **Balancear o teste não muda o modelo.** Recall, acerto de `sem_efeito` e acurácia balanceada ficam iguais; mudam só a precisão e o F1, porque há menos ar parado para errar. A acurácia balanceada (0,962) já é a métrica que não depende da proporção.
- **Balancear o treino por corte piora o modelo.** Para igualar as classes, sobram 161 das 9.326 tentativas de ar parado, e o modelo não aprende a variedade do ambiente. Ele passa a errar metade do `sem_efeito` (1.653 alarmes falsos) para ganhar 2 bebidas.
- **Decisão:** treino com tudo, sem peso (o grid testou pesos e escolheu nenhum). No relatório, apresentar o teste real e citar a acurácia balanceada e o recall por classe.

## Tudo o que foi testado sem dados novos (25–26/11)

Cada linha foi medida deixando um arquivo de fora, com os dados reais e sem as cópias. Só ficou o que melhorou.

| Tentativa | Resultado | Ficou? |
| --- | --- | --- |
| Floresta sem peso, todas as features (**produção**) | F1 0,917; acurácia balanceada 0,919; recall de bebida 0,842; precisão 0,832 | **sim** |
| Árvore de decisão única | perfume e conversa piores; `drink_1` 0,63 | não |
| KNN | recall 0,76–0,83; precisão 0,48–0,75 | não |
| Peso da bebida escolhido no grid | o grid escolheu nenhum peso | — (é a produção) |
| Peso cheio para a bebida | perfume vira bebida (0,17) | não |
| Limiar escolhido no treino | com dados reais, cai para ~0,2 e gera muito alarme falso | não |
| Treino balanceado por corte | acerto sem efeito 0,47 | não |
| Corte de ar parado por arquivo | perfume 0,17 nas árvores | não |
| Sem os níveis absolutos (só subidas) | recall de bebida 0,22–0,76 | não |
| Sem o nível absoluto de umidade | recall 0,49–0,76 | não |
| + subida contra o começo do arquivo (`*_rise_comeco`) | F1 0,901; precisão 0,787 (ligeiramente pior) | não |
| + 3 variações sintéticas de cada sopro real (opção 2) | recall 0,909, mas precisão 0,503 | não |

**Conclusão:** com os dados de hoje, a floresta sem peso, com todas as features e decisão no 0,5, é a melhor configuração encontrada. O que limita o modelo é a falta de exemplos de enxaguante (1 arquivo) e de sopro sem bebida (1 arquivo curto); nenhuma mudança de modelo resolve isso. Tabelas em `candidatos.csv`, `opcoes_1_2.csv`, `variacoes_sem_logistica.csv` e `balanceamento_treino_teste.csv`.

## Atualização: limpeza dos sopros de bebida (26/11, noite)

**Origem dos CSVs de 05/11.** `leituras_bebida1/2/3`, `leituras_conversa1`, `leituras_listerine`, `leituras_perfume` e `leituras_ambiente` foram gravados em 05/11 à noite (commits `8afa7fb`, `8a6dfe1`, `2530266` e `1a8b6eb`, de Artur). É antes do ajuste de alimentação de 10/11, com o sensor subalimentado.

Teste com os dois treinos, avaliando só os 12 arquivos de depois do ajuste (`antes_depois_ajuste.csv`, `alertas_simulados.csv`):
- sem os arquivos de 05/11, o recall por janela sobe (0,80 → 0,90);
- os alertas, que precisam de 3 janelas seguidas, ficam iguais: 4 de 4 sessões de bebida detectadas nos dois casos;
- com os arquivos de 05/11 há menos alertas falsos: 1 contra 3 em 4,3 h de ar parado e perfume.

**Os arquivos de 05/11 ficam no treino.**

**Limpeza dos sopros** (`src/limpeza_sopros.py`). Nos arquivos de bebida ninguém marcou o sopro, e muitos trios com PPM ≥ 0,6 são o sensor ainda descendo do sopro anterior. Agora um trio de bebida só fica se o MQ-3 **e** a umidade sobem em relação aos 15 s anteriores. Dos 330 trios, ficam 246.

**Correção da regra do PPM.** Nos arquivos de 05/11, o recorte pela umidade agora entra quando a **mediana** do PPM fica abaixo de 0,6. Antes a regra só entrava se o PPM nunca chegasse a 0,6, e `leituras_bebida1` ficava com só 2 sopros por causa de um único 0,6; agora tem 34.

| Cada arquivo de fora (19) | Antes da limpeza | **Com a limpeza (produção)** |
| --- | ---: | ---: |
| Acurácia balanceada | 0,919 | **0,946** |
| Recall de bebida | 0,842 | **0,898** |
| Acerto sem efeito | 0,996 | 0,995 |
| Média por arquivo | 0,877 | **0,900** |
| Precisão de bebida | 0,832 | 0,765 |
| F1 macro | 0,917 | 0,911 |
| `11_alcool` / `11_alcool2` / `14_Alcool3` | 0,57 / 0,62 / 0,93 | 1,00 / 0,70 / 0,79 |
| Conversa / enxaguante | 0,75 / 0,00 | 0,77 / 0,00 |

**Teste final** (`final.json`), com 3.258 tentativas: recall de bebida 0,814 (96/118), acerto sem efeito 0,996 (13 alarmes falsos), precisão de bebida 0,881, acurácia balanceada 0,905. A floresta ficou com profundidade 3. Por arquivo: `producao_por_arquivo*.csv`.

## Sopros sem álcool de 27/11 (retreino de 02/12)

**Dados novos:** p01, p02 e p03 (placa atual, 90 s cada). No total, 6 sopros marcados: p02 e p03 marcados ao vivo com Enter e `f`, p01 marcado depois pelo relógio. O 2º sopro de p01 foi descartado porque não coincidia com nenhum sopro nos dados. Duas linhas do `attempts.csv` foram corrigidas (vírgulas sem aspas).

**Defeitos corrigidos antes do retreino:**
- O nome `..._sopro_sem_alcool_...` contém "alcool", e a preparação tratava esses arquivos como bebida. Agora "sem_alcool" no nome não conta como bebida.
- A preparação reescrevia as tentativas de todos os arquivos sem álcool e apagaria as marcações. Agora, se uma sessão tem alguma tentativa que a preparação não criou (marcada na ponte ou à mão), ela fica como está (`src/marcacoes.py`).

**Resultado:**

| | Antes (26/11) | Depois (02/12) |
| --- | ---: | ---: |
| Modelo anterior nos 6 sopros novos | — | 6/6 corretos (`sem_efeito`) |
| Um arquivo de fora: acurácia balanceada | 0,946 | 0,937 |
| Um arquivo de fora: recall de bebida | 0,898 | 0,878 |
| Um arquivo de fora: precisão de bebida | 0,765 | 0,824 |
| Teste final: recall / acerto sem efeito | 0,814 / 0,996 | 0,805 / 0,996 |

| Sessão nova testada sem ser vista | Acerto |
| --- | ---: |
| p01 (1 sopro) | 1,00 |
| p02 (2 sopros) | 1,00 |
| p03 (3 sopros) | 0,33 |

**Leitura:**
- O modelo já acertava sopros sem álcool de pessoas que ele nunca viu (6 de 6 com o modelo anterior). Os dados novos confirmam isso, mas, por serem só 6 linhas contra ~12 mil, mexem pouco no modelo. As diferenças acima ficam dentro da variação esperada com tão poucos exemplos.
- Os 2 erros em p03 são o 2º e o 3º sopros, feitos com a umidade ainda em 75–79% do sopro anterior. Com a umidade já alta e quase sem subida, eles se parecem com os arquivos de bebida, em que a umidade fica alta o tempo todo. O 1º sopro de p03, com o sensor em repouso, foi classificado certo (P(sob efeito) = 0,23).
- **Para as próximas coletas:** sessões de 2 min, com só 2 sopros por pessoa (aos ~25 s e aos ~70 s), para a umidade voltar à base; mais pessoas; e o enxaguante, que continua em 0%.
