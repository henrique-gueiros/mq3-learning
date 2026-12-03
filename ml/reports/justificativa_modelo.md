# Roteiro para o relatório: escolha do modelo de produção

Este roteiro reúne o que foi analisado e os números de cada análise. O texto do relatório é da equipe. Tabelas completas em `modelo_producao.md` e nos CSVs citados.

## 1. Problema e critério de escolha

- Classes: `sob_efeito` ("bebeu nas condições do experimento") e `sem_efeito` (ar limpo, perfume, enxaguante, conversa). O sistema não mede embriaguez nem mg/L.
- **Critério:** recall de `sob_efeito` primeiro (`decisoes_projeto_ml.pdf`: deixar passar quem bebeu é o erro mais grave), sem perder o controle dos alarmes falsos.
- **Métricas usadas:** recall por classe, acurácia balanceada, acerto por arquivo e alertas simulados. **Não usamos** a acurácia simples nem a precisão por janela como métrica principal, porque o desequilíbrio entre as classes as distorce.

## 2. Dados

- 19 CSVs reais da placa (1 participante, 05/11, 12/11 e 13–14/11). Nenhum dado sintético no treino nem no teste.
- **Leituras copiadas** no fim dos 4 CSVs de álcool (por orientação do professor): no pipeline elas contam uma vez (`src/copias.py`). Repetiam os mesmos sopros e, numa validação, apareciam no teste como cópia do treino, inflando as métricas.
- **Sopros de bebida sem marcação:** um trio de amostras só conta como sopro se o MQ-3 e a umidade sobem em relação aos 15 s anteriores (`src/limpeza_sopros.py`). Os demais eram o sensor descendo do sopro anterior. Ficam 246 de 330.
- **Arquivos de 05/11** (antes do ajuste de voltagem de 10/11): ficam no treino. Ver a seção 5.
- **Desequilíbrio:** ~90 janelas de ar parado para cada uma de bebida. Balancear o treino por corte foi testado e piorou (seção 4).

## 3. Como avaliamos (por que é confiável)

- **Um arquivo de fora por vez:** cada arquivo é testado por um modelo treinado nos outros. O arquivo inteiro, com as cópias dele, fica de um lado só, e o grid search escolhe os hiperparâmetros só dentro do treino (`GroupKFold` por arquivo).
- **O teste nunca é reamostrado:** mantém a proporção real.
- **Cada arquivo pesa igual** na média por arquivo, para os 7.700 registros de um ambiente não esconderem os 100 de perfume.
- **Alertas simulados:** previsões em ordem de tempo, uma janela a cada 3 s, alerta com 3 janelas `sob_efeito` seguidas, como a tela faz.
- **Limite a declarar:** janelas vizinhas do mesmo arquivo são quase iguais, então o número de exemplos independentes é pequeno (19 arquivos, 1 participante).

## 4. Modelos e variações comparados

| Testado | Resultado (um arquivo de fora) | Decisão |
| --- | --- | --- |
| Baseline (classe mais comum) | recall de bebida 0 | referência |
| KNN | recall 0,76–0,83, precisão 0,48–0,75 | não |
| Árvore de decisão | pior em perfume e conversa | não |
| **Floresta (Random Forest)** | melhor média por arquivo | **sim** |
| Peso para a bebida (grid: nenhum, 2x, 4x, balanceado) | o grid escolheu nenhum; peso cheio faz o perfume virar bebida | sem peso |
| Limiar escolhido no treino | com dados reais cai para ~0,2 e gera muito alarme falso | decisão no 0,5 |
| Treino balanceado por corte | acerto sem efeito 0,47 | não |
| Sem os níveis absolutos das features | recall 0,22–0,76 | não |
| Subida contra o começo do arquivo | ligeiramente pior | não |
| Variações sintéticas dos sopros (só no treino) | recall 0,91, precisão 0,50 | não |
| Limpeza dos sopros de bebida | acurácia balanceada 0,919 → 0,946, recall 0,842 → 0,898 | **sim** |

Regressão logística não entrou, porque não foi conteúdo da disciplina.

## 5. Análise de sensibilidade: dados de 05/11 (voltagem antiga)

Avaliação só nos 12 arquivos de depois do ajuste, que representam a placa da demonstração (`historico/meio_termo.csv`).

| Treino | Recall bebida | Precisão bebida | Acurácia balanceada | Sessões com alerta | Alertas falsos em 4,3 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Com 05/11 (escolhido)** | 0,846 | **1,000** | 0,923 | **4/4** | **0** |
| Sem as bebidas de 05/11 | 0,691 | 0,924 | 0,845 | 4/4 | 1 |
| Sem nada de 05/11 | 0,967 | 0,684 | 0,981 | 4/4 | 2 |

**Leitura:**
- Tirar os dados de 05/11 sobe o recall **por janela**, mas não muda o número de sessões de bebida detectadas (4/4) e traz alertas falsos.
- Tirar só as bebidas de 05/11 piora tudo: os sopros úmidos sem bebida da voltagem antiga se parecem com as bebidas da placa atual.
- **Mantivemos todos os dados:** mesma detecção de sessões, zero alertas falsos, e são os únicos exemplos de conversa e de enxaguante.

## 6. Resultado do modelo escolhido

Floresta, MQ-3 + MQ-135 + DHT11, sem peso, decisão no 0,5.

- **Um arquivo de fora (19 arquivos):** acurácia balanceada 0,946, recall de bebida 0,898, acerto sem efeito 0,995, média por arquivo 0,900.
- **Só a placa atual (12 arquivos):** recall 0,846, precisão 1,00, 4/4 sessões de bebida com alerta e 0 alertas falsos em 4,3 h.
- **Por arquivo:** ar parado, ambientes e perfumes 98–100%; bebidas 70–100%; conversa 77%; enxaguante 0%.

## 7. Limitações (declarar)

- Enxaguante (1 arquivo) e conversa (1 arquivo curto) não têm exemplos suficientes; o modelo erra o enxaguante.
- Um participante e poucos dias; as 4 sessões de bebida e as 4,3 h de ambiente mostram tendência, não taxa garantida.
- Sopros de bebida sem marcação na ponte; a limpeza é uma aproximação.
- O MQ-3 também reage ao hálito sem álcool e à umidade; o sistema não é etilômetro.

## 8. Próximos passos

Coletar enxaguante (3–5 sessões), sopro sem bebida de várias pessoas (5 ou mais), álcool no ambiente sem sopro e mais bebidas com os sopros marcados na ponte. Depois, retreinar pelo DAG e repetir a avaliação com um arquivo (ou um participante) de fora.
