# Relatórios de ML

| Arquivo | O que é | Mede generalização? |
| --- | --- | --- |
| `modelo_producao.md`, `historico/opcoes_1_2*.csv` | **Modelo de produção de 26/11** (sem cópias, dados reais excluídos de volta, sem regra de janela, sem limiar) e o teste da opção 2 (variações) | sim |
| `final.json`, `experiment.csv`, `folds.csv`, `figuras/` | Saída do pipeline (DAG `dataset_para_treino`, 26/11/2026), floresta sem peso e limiar 0,51, teste por arquivo (`ml/config/split.json`) | sim: o teste tem 4 arquivos que o treino não viu |
| `por_arquivo.*` | Validação deixando um arquivo de fora, 12 arquivos, 3 modelos (`python -m src.por_arquivo`) | sim: cada arquivo é testado sem ser visto |
| `variacoes_sem_logistica.*` | KNN, árvore e floresta; peso no grid, sem peso, corte e limiar escolhido no treino (melhor: floresta sem peso + limiar) | sim |
| `variacoes.*` | Arquivo de fora com balanceamento (peso, sem peso, corte por arquivo) e features (todas, só variação) | sim |
| `historico/grid_search_cinco_testes.*` | Cinco recortes só com tentativas originais | sim |
| `historico/grid_search_tres_sensores.*`, `historico/grid_search_dados_novos.*` | Validação cruzada por arquivo; teste nas cópias | a validação sim; o teste nas cópias não (ver a nota em cada arquivo) |
| `historico/grid_search_balanceado.pdf` | Classes equilibradas; 1.195 das 1.389 tentativas `sob_efeito` são cópias, e uma cópia cai no mesmo fold que o original | não |
| `figuras_eda/` | Figuras do `notebooks/01_eda.ipynb` | — |
| `historico/` | Análises intermediárias que levaram ao modelo de produção: grid search antigo, opções 1 e 2, meio-termo (`meio_termo*.csv`), antes e depois do ajuste e balanceamento | ver cada linha acima |

As leituras copiadas no fim dos quatro CSVs de álcool foram acrescentadas por orientação do professor. Desde 26/11 o pipeline as conta uma vez só (`src/copias.py`): elas repetiam os mesmos sopros e inflavam as métricas. Os relatórios anteriores a 26/11 foram feitos com elas.
