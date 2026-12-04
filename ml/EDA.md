# Análise exploratória (EDA) — Sopro Seguro

Resumo do notebook [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb), que explora o *bootstrap dataset* da equipe e justifica a preparação dos dados. Cada seção cita a data do diário da equipe, mostra os números e termina com um veredito factual: **confirmado**, **não confirmado** ou **não avaliado neste lote**.

A interpretação de cada seção está no notebook, escrita a partir do diário de progresso da equipe (`docs/relatorio/`). Este arquivo resume os números.

Para rodar o notebook (de dentro de `ml/`, com o ambiente ativo):

```bash
jupyter lab notebooks/01_eda.ipynb
```

As figuras ficam em [`reports/figuras_eda/`](reports/figuras_eda/).

## 0. Fonte dos dados

- **Sessões:** o firmware grava um CSV por sessão, copiado para `data/placa/`.
- **Lote de treino:** o manifesto `applications/dados/lote-2026-11.csv` diz quais 12 arquivos formam o lote, com caso (`clean`, `drink`, `perfume`), participante e data.
- **Montagem:** o dataset sai das mesmas funções de `src/` que o `prepare` usa.
- **Fora da análise:**
  - `leituras_novos_acima_08.csv`: é um recorte de outros arquivos, não uma sessão;
  - `leituras_20_sensor_Instavel.csv`: a equipe marcou o sensor como instável.

## 1. Visão geral

![Volume e ausentes](reports/figuras_eda/01_volume_e_ausentes.png)

![Ambiente no fim de semana](reports/figuras_eda/01_ambiente_fim_de_semana.png)

**Veredito: descrito.**

- 1 código de participante (`equipe`), 12 sessões, 2 dias. Nos arquivos de bebida, **várias pessoas da equipe sopraram, uma seguida da outra**; a coleta não separou quem soprou cada vez, então todas ficaram com o mesmo código.
- 194 `sob_efeito` × 11.131 `sem_efeito`.
- Uma única sessão de ambiente soma 68% das linhas.

## 2. Mudança de alimentação em 10/11 (≈3,8 V → ≈4,8 V)

![MQ-3 por esquema de alimentação](reports/figuras_eda/02_mq3_por_esquema.png)

**Veredito: não avaliado neste lote** (sem CSV anterior a 10/11).

- Nenhum CSV do repositório é anterior a 10/11.
- A mediana do MQ-3 em ar ambiente vai de ≈630 a ≈2200, conforme o arquivo.
- PPM máximo do firmware: 3,8 e 2,6 (o diário cita ≈12).

A decisão sobre as sessões antigas (incluir, excluir ou marcar) é da equipe.

## 3. Hipóteses de 29/10: qual sensor sobe em cada caso

![Sessões de exemplo](reports/figuras_eda/03_sessoes_exemplo.png)

![Curvas alinhadas no sopro](reports/figuras_eda/03_curvas_alinhadas.png)

**Veredito: não confirmado.** Álcool 70% não avaliado neste lote.

- **Bebida:**
  - 29% das tentativas com os três sensores subindo;
  - 22% só com MQ-3 e MQ-135;
  - 13% sem subida.
- **`clean`:** ≈70% em "MQ-3 + MQ-135".
- 11 trios `clean` passam de 60% de umidade.
- Nenhuma sessão de álcool 70% no lote.

## 4. A umidade separa as classes sozinha?

![AUC por feature](reports/figuras_eda/04_auc_por_feature.png)

![Umidade por classe](reports/figuras_eda/04_umidade_por_classe.png)

**Veredito: confirmado nos dados atuais.**

- `humidity_peak`:
  - AUC de 0,998;
  - uma árvore de um nó só chega a acurácia balanceada de 0,99 (corte ≈54%, importância ≈97%).
- `humidity_before`: AUC de 0,99.
- A árvore com as 17 features chega a 0,90.
- Base: 4 sessões de bebida, com várias pessoas soprando em sequência (um código só, `equipe`).

Esse resultado motivou a coleta de **sopros sem álcool** (27/11): sem eles, "umidade alta" separa só "soprou" de "não soprou".

## 5. Perfume, gelo e forma de soprar (12/11)

![Perfume](reports/figuras_eda/05_perfume.png)

- **Perfume, MQ-3 abaixo de 0,8 PPM:** confirmado (máximo de 0,8 nos dois arquivos).
- **Perfume, MQ-135 entre 1200 e 1500:** confirmado no arquivo do lote (máximo de 1488). Fora do lote passa de 1500.
- **Bebida com gelo × sem gelo:** não avaliado neste lote (nenhuma tentativa anotada).
- **Boca aberta × sopro:** não avaliado neste lote (nenhuma tentativa anotada).

## 6. A temperatura difere entre as classes?

![Temperatura](reports/figuras_eda/06_temperatura.png)

**Veredito: confirmado.**

- Temperatura antes do sopro: mediana de ≈29,4 °C nas duas classes, AUC de 0,44.
- Subida da temperatura: AUC de 0,63 (0,2 °C × 0,1 °C).
- No mesmo dia, 11 `sem_efeito` × 194 `sob_efeito`.

Por isso a temperatura fica fora das features.

## 7. Distribuição das features e correlação

![Distribuição das features](reports/figuras_eda/07_distribuicao_features.png)

![Correlação de Spearman](reports/figuras_eda/07_correlacao.png)

- Um par tem |correlação| ≥ 0,9: `humidity_before` × `humidity_peak` (0,995).
- `mq135_mq3_rise_ratio` chega a 231.

## 8. Decisões de preparação

A seção 8 do notebook tem uma tabela com três colunas para cada etapa: o que o pipeline faz, por quê, e o que a EDA sugere revisar. As etapas são:

- limpeza de arquivos;
- linhas inválidas;
- recorte dos sopros;
- janelas;
- features;
- separação treino/teste.

Decisões da equipe (03/12/2026): sessões antigas **marcadas** (coluna `periodo`); aquecimento do MQ-3, trios longos, janelas sobrepostas e amostras por sessão **mantidos como estão**, porque o modelo servido foi treinado e avaliado com essa preparação.

Próximas coletas sugeridas pela análise:

1. sopros sem álcool (feito em 27/11, seção 9 abaixo);
2. álcool 70% nas mãos e em borrifo;
3. anotar gelo e forma de soprar.

## 9. Sopros sem álcool (27/11)

Pergunta: a umidade separa "bebeu" ou só "soprou"? Seis sopros sem álcool de três participantes, comparados com os sopros de bebida do lote (medianas):

| Feature | Sopro sem álcool | Bebida (lote) | `sem_efeito` do lote |
| --- | --- | --- | --- |
| `humidity_rise` | 17,3 | 6,0 | 0,0 |
| `mq3_rise` | 55,0 | 263,5 | 105,5 |
| `mq3_peak` | 1146,5 | 2210,0 | 770,0 |
| `mq135_rise` | 79,2 | 146,0 | 91,0 |

O modelo servido classificou as 6 tentativas como `sem_efeito`: P(sob_efeito) de 0,03 a 0,26 no modelo de 02/12, quando o notebook foi rodado, e de 0,04 a 0,29 no modelo retreinado em 03/12. As 3 de p03 estão fora do treino.

**Veredito: a umidade não decide sozinha.** Ela marca que houve sopro; a combinação com o MQ-3 e o MQ-135 é que indica álcool.

![Sopro sem álcool](reports/figuras_eda/09_sopro_sem_alcool.png)

Como ler: o grupo "sem_efeito do lote" inclui o **perfume**, que tem álcool e sobe o MQ-3, e as **amostras avulsas de ambiente**, que variam muito ao longo das horas. Por isso a subida do MQ-3 desse grupo chega a +2.400. O que a figura compara é o sopro sem álcool: umidade alta como na bebida, mas MQ-3 e MQ-135 quase parados.

## Onde isso vai depois

As features (15 s antes e 30 s depois de cada sopro, 17 no total), o treino e os resultados estão no [README de ML](README.md).
