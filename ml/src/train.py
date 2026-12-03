"""Treino, comparação de modelos e experimento por conjunto de sensores.

O rótulo é binário: ``sob_efeito`` (bebeu) ou ``sem_efeito`` (não bebeu, mesmo
com perfume ou álcool em gel). Para cada conjunto de sensores
e cada modelo, o desempenho é estimado com **validação cruzada aninhada por
grupo**, usando só o treino:

- o laço externo (``divisor_por_grupo``) separa participantes/sessões para avaliar;
- o laço interno (``GridSearchCV`` com o mesmo divisor) escolhe os
  hiperparâmetros usando apenas os grupos de treino daquela rodada.

Cada arquivo de sessão tem uma classe só. Com ``GroupKFold`` (e até com
``StratifiedGroupKFold``) um fold podia validar só com ``sem_efeito``, e o F1
macro ficava em 0,5 mesmo acertando tudo. O divisor reparte os arquivos de cada
classe entre os folds para toda validação ter as duas.

Assim nenhuma pessoa avaliada participa da escolha dos hiperparâmetros. O
conjunto de teste só é usado uma vez, para o melhor modelo.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.features import SENSOR_SETS, feature_columns

MIN_GROUPS = 3
# O arquivo servido não é o maior F1 da comparação: é a floresta sem peso,
# decidindo no 0,5 padrão (ver modelo_de_producao). O limiar escolhido no
# treino saiu em 26/11: com dados reais, sem as cópias, ele caía para ~0,2 e
# marcava metade do ar parado do teste como bebida.
CRITERIO_FINAL = "floresta sem peso (class_weight=None), decisão no 0,5 padrão do predict"
# Peso da classe sob_efeito testado no grid das árvores: nenhum, 2x, 4x ou balanceado (~9x).
PESOS_BEBIDA = [None, {"sem_efeito": 1, "sob_efeito": 2}, {"sem_efeito": 1, "sob_efeito": 4}, "balanced"]
POSITIVE = "sob_efeito"


@dataclass
class ModelSpec:
    """Um modelo candidato e a grade de hiperparâmetros a testar."""

    pipeline: Pipeline
    grid: dict


def modelo_de_subida() -> ModelSpec:
    """Regra que exige subida de umidade e de MQ-3, com limiares do treino.

    Não tem grade: o ``fit`` mede os limiares nas tentativas daquele fold.
    """
    from src.regra_subida import RegraDeSubida

    imputer = ("imputer", SimpleImputer(strategy="median", keep_empty_features=True))
    return ModelSpec(Pipeline([imputer, ("clf", RegraDeSubida())]), {})


def model_specs(seed: int = 42, n_estimators: int = 100) -> dict[str, ModelSpec]:
    """Modelos comparados. ``baseline`` sempre prevê a classe mais comum.

    Todos começam com ``SimpleImputer`` porque o MQ-135 e o DHT11 podem ter
    leituras vazias. Nas árvores, o peso da bebida entra no grid
    (``PESOS_BEBIDA``): peso cheio (``balanced``, ~9x) empurra casos do meio,
    como o perfume, para ``sob_efeito``; sem peso, passa mais bebida. O grid
    escolhe o meio-termo só com o treino. Regressão logística ficou de fora
    porque a disciplina não a cobriu; o KNN entra no lugar.
    """
    imputer = ("imputer", SimpleImputer(strategy="median", keep_empty_features=True))
    return {
        "baseline": ModelSpec(Pipeline([imputer, ("clf", DummyClassifier(strategy="most_frequent"))]), {}),
        "knn": ModelSpec(
            Pipeline([imputer, ("scaler", StandardScaler()), ("clf", KNeighborsClassifier())]),
            {"clf__n_neighbors": [5, 15, 31], "clf__weights": ["uniform", "distance"]},
        ),
        "decision_tree": ModelSpec(
            Pipeline([imputer, ("clf", DecisionTreeClassifier(random_state=seed))]),
            {"clf__max_depth": [2, 3, 5, None], "clf__min_samples_leaf": [1, 3], "clf__class_weight": PESOS_BEBIDA},
        ),
        "random_forest": ModelSpec(
            Pipeline(
                [
                    imputer,
                    (
                        "clf",
                        RandomForestClassifier(n_estimators=n_estimators, random_state=seed),
                    ),
                ]
            ),
            {"clf__max_depth": [3, None], "clf__min_samples_leaf": [1, 3], "clf__class_weight": PESOS_BEBIDA},
        ),
    }


def spec_final(model_name: str, seed: int = 42, n_estimators: int = 100) -> ModelSpec:
    """Spec do modelo gravado. A floresta de produção não busca ``class_weight``.

    A comparação em ``run_experiment`` continua com ``model_specs`` e o grid
    ``PESOS_BEBIDA``. Só o arquivo servido fixa o peso em nenhum: peso cheio
    marcava perfume como ``sob_efeito``.
    """
    spec = model_specs(seed, n_estimators=n_estimators)[model_name]
    if model_name == "random_forest":
        spec = replace(spec, grid={**spec.grid, "clf__class_weight": [None]})
    return spec


def compute_metrics(y_true: pd.Series, y_pred: pd.Series, labels: list[str]) -> dict:
    """F1 macro, acurácia balanceada e precisão/recall de cada classe."""
    metrics = {
        "f1_macro": f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
    }
    recalls = recall_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    precisions = precision_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    for label, recall, precision in zip(labels, recalls, precisions):
        metrics[f"recall_{label}"] = float(recall)
        metrics[f"precision_{label}"] = float(precision)
    return {key: float(value) for key, value in metrics.items()}


class DivisorPorGrupoComAsDuasClasses:
    """Folds por grupo em que toda validação tem as duas classes.

    Cada grupo (arquivo de sessão) fica inteiro de um lado. Os grupos de cada
    classe são repartidos entre os folds, do maior para o menor, sempre no fold
    com menos tentativas daquela classe: com ``n_splits`` no máximo igual ao
    número de grupos da classe mais rara, cada fold recebe pelo menos um grupo
    de cada classe. O ``StratifiedGroupKFold`` só aproxima as proporções e, em
    02/12/2026, deixou um fold sem nenhum arquivo de bebida.

    Um grupo com as duas classes (separação por participante) conta na classe
    que mais aparece nele.
    """

    def __init__(self, n_splits: int):
        self.n_splits = n_splits

    def get_n_splits(self, X=None, y=None, groups=None) -> int:
        return self.n_splits

    def split(self, X, y, groups):
        y = pd.Series(np.asarray(y)).astype(str)
        grupos = pd.Series(np.asarray(groups)).astype(str)
        por_grupo = pd.DataFrame({"y": y, "g": grupos}).groupby("g")["y"]
        classe = por_grupo.agg(lambda s: s.value_counts().idxmax())
        tamanho = por_grupo.size()
        fold_do_grupo: dict[str, int] = {}
        for deslocamento, (_, membros) in enumerate(classe.groupby(classe)):
            carga = [0] * self.n_splits
            ordem = sorted(membros.index, key=lambda g: (-tamanho[g], g))
            for posicao, g in enumerate(ordem):
                # primeiro um grupo por fold, depois sempre no fold mais leve
                # (cada classe começa num fold diferente, para nenhum ficar vazio
                # quando uma classe tem menos grupos que folds)
                if posicao < self.n_splits:
                    fold = (posicao + deslocamento) % self.n_splits
                else:
                    fold = carga.index(min(carga))
                fold_do_grupo[g] = fold
                carga[fold] += int(tamanho[g])
        fold_de_cada_linha = grupos.map(fold_do_grupo).to_numpy()
        for fold in range(self.n_splits):
            if not (fold_de_cada_linha == fold).any():
                continue
            yield np.flatnonzero(fold_de_cada_linha != fold), np.flatnonzero(fold_de_cada_linha == fold)


def divisor_por_grupo(n_splits: int) -> DivisorPorGrupoComAsDuasClasses:
    """Folds com cada grupo inteiro de um lado e as duas classes em cada validação."""
    return DivisorPorGrupoComAsDuasClasses(n_splits)


def n_folds_possivel(n_desejado: int, y: pd.Series, groups: pd.Series) -> int:
    """Quantos folds cabem com as duas classes em cada um: no máximo, os grupos da classe mais rara."""
    grupos_por_classe = pd.DataFrame({"y": y.astype(str), "g": groups.astype(str)}).groupby("y")["g"].nunique()
    return int(min(n_desejado, groups.nunique(), grupos_por_classe.min()))


def grade_que_cabe(grid: dict, menor_treino: int) -> dict:
    """Tira da grade os ``n_neighbors`` maiores que o menor treino interno.

    Com poucos arquivos, um fold de treino pode ter menos tentativas que o
    número de vizinhos, e o KNN não consegue prever. Se nenhum valor cabe,
    fica o próprio tamanho do menor treino.
    """
    chave = "clf__n_neighbors"
    if chave not in grid:
        return grid
    cabem = [k for k in grid[chave] if k <= menor_treino]
    return {**grid, chave: cabem or [max(1, menor_treino)]}


def fit_with_search(
    spec: ModelSpec,
    X: pd.DataFrame,
    y: pd.Series,
    groups: pd.Series,
    n_inner: int,
    scoring: str,
    grade: list | None = None,
) -> tuple[Pipeline, dict]:
    """Ajusta o modelo escolhendo hiperparâmetros por validação cruzada por grupo.

    Com ``grade`` (lista), acrescenta nela o resultado de cada combinação avaliada:
    ``params``, média e desvio da métrica nos folds internos e a posição.
    """
    n_inner = n_folds_possivel(n_inner, y, groups)
    if not spec.grid or n_inner < 2:
        modelo = clone(spec.pipeline)
        vizinhos = modelo.get_params().get("clf__n_neighbors")
        if vizinhos is not None and vizinhos > len(X):
            modelo.set_params(clf__n_neighbors=len(X))
        return modelo.fit(X, y), {}
    cv = list(divisor_por_grupo(n_inner).split(X, y, groups))
    grid = grade_que_cabe(spec.grid, min(len(treino) for treino, _ in cv))
    search = GridSearchCV(clone(spec.pipeline), grid, scoring=scoring, cv=cv)
    search.fit(X, y, groups=groups)
    if grade is not None:
        resultados = search.cv_results_
        for i, params in enumerate(resultados["params"]):
            grade.append(
                {
                    "params": params,
                    f"{scoring}_media": float(resultados["mean_test_score"][i]),
                    f"{scoring}_desvio": float(resultados["std_test_score"][i]),
                    "posicao": int(resultados["rank_test_score"][i]),
                }
            )
    return search.best_estimator_, search.best_params_


@dataclass
class ResultadoCV:
    """O que a validação cruzada aninhada devolve para um modelo.

    Attributes:
        predictions: classe prevista para cada tentativa, fora da amostra.
        scores: probabilidade de ``sob_efeito`` fora da amostra (vazio se o
            modelo não tem ``predict_proba``).
        chosen_params: hiperparâmetros escolhidos em cada fold externo.
        folds: uma entrada por fold externo, com as métricas de validação e o
            F1 macro no próprio treino do fold (``f1_macro_treino``). F1 de
            treino muito acima do de validação indica overfitting; os dois
            baixos indicam underfitting.
    """

    predictions: pd.Series
    scores: pd.Series
    chosen_params: list[dict] = field(default_factory=list)
    folds: list[dict] = field(default_factory=list)


def scores_sob_efeito(model, X: pd.DataFrame) -> np.ndarray | None:
    """Probabilidade de ``sob_efeito`` para cada linha, ou ``None`` se não houver."""
    if not hasattr(model, "predict_proba"):
        return None
    classes = [str(c) for c in model.classes_]
    if POSITIVE not in classes:
        return None
    return model.predict_proba(X)[:, classes.index(POSITIVE)]


def roc_auc(y_true: pd.Series, scores: pd.Series | np.ndarray | None) -> float:
    """Área sob a curva ROC com ``sob_efeito`` como positivo (NaN se não der para calcular)."""
    if scores is None:
        return float("nan")
    scores = pd.Series(np.asarray(scores, dtype=float), index=pd.Series(y_true).index)
    valid = scores.notna()
    y = (pd.Series(y_true).astype(str) == POSITIVE)[valid]
    if y.nunique() < 2:
        return float("nan")
    return float(roc_auc_score(y, scores[valid]))


def checar_sessoes_nos_grupos(train: pd.DataFrame, group_by: str) -> None:
    """Falha se uma sessão aparece em mais de um grupo.

    O prepare já tira a tentativa cuja janela de features pega o sopro
    anterior. Se a mesma sessão caísse em dois grupos, a validação por grupo ainda
    poderia pôr uma amostra no treino e a vizinha na validação.
    """
    if "session_file" not in train.columns or group_by == "session_file":
        return
    grupos_por_sessao = train.groupby("session_file")[group_by].nunique()
    partidas = sorted(str(s) for s in grupos_por_sessao[grupos_por_sessao > 1].index)
    if partidas:
        raise ValueError(
            f"sessões em mais de um {group_by} (amostras vizinhas vazariam entre treino e validação): "
            f"{partidas[:10]}"
        )


def nested_cv_predict(
    spec: ModelSpec,
    X: pd.DataFrame,
    y: pd.Series,
    groups: pd.Series,
    n_outer: int = 5,
    n_inner: int = 3,
    scoring: str = "f1_macro",
) -> ResultadoCV:
    """Previsões fora da amostra para cada tentativa, via validação cruzada aninhada.

    Além das previsões, guarda as métricas de cada fold externo (para o desvio
    entre folds) e o F1 macro no treino de cada fold (para comparar com a validação).
    """
    y = y.astype(str)
    labels = sorted(y.unique())
    n_outer = max(2, n_folds_possivel(n_outer, y, groups))
    predictions = pd.Series(index=y.index, dtype=object)
    scores = pd.Series(np.nan, index=y.index, dtype=float)
    resultado = ResultadoCV(predictions, scores)
    for fold, (train_idx, test_idx) in enumerate(divisor_por_grupo(n_outer).split(X, y, groups)):
        X_train, y_train = X.iloc[train_idx], y.iloc[train_idx]
        model, params = fit_with_search(spec, X_train, y_train, groups.iloc[train_idx], n_inner, scoring)
        fold_pred = pd.Series(model.predict(X.iloc[test_idx]), index=y.index[test_idx]).astype(str)
        predictions.iloc[test_idx] = fold_pred.to_numpy()
        fold_scores = scores_sob_efeito(model, X.iloc[test_idx])
        if fold_scores is not None:
            scores.iloc[test_idx] = fold_scores
        train_pred = pd.Series(model.predict(X_train), index=y_train.index).astype(str)
        resultado.chosen_params.append(params)
        resultado.folds.append(
            {
                "fold": fold,
                "n_treino": len(train_idx),
                "n_validacao": len(test_idx),
                **{f"n_{c}_validacao": int((y.iloc[test_idx] == c).sum()) for c in labels},
                **compute_metrics(y.iloc[test_idx], fold_pred, labels),
                "roc_auc": roc_auc(y.iloc[test_idx], fold_scores),
                "f1_macro_treino": float(
                    f1_score(y_train, train_pred, labels=labels, average="macro", zero_division=0)
                ),
            }
        )
    resultado.predictions = predictions.astype(str)
    return resultado


def run_experiment(
    train: pd.DataFrame,
    group_by: str = "participant_id",
    sensor_sets: list[str] | None = None,
    scoring: str = "f1_macro",
    seed: int = 42,
    models: dict[str, ModelSpec] | None = None,
    return_folds: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    """Compara modelos e conjuntos de sensores com validação cruzada aninhada.

    As métricas sem sufixo juntam as previsões de todos os folds. ``<métrica>_std``
    é o desvio padrão entre os folds externos (estabilidade). ``f1_macro_treino``
    é a média do F1 no treino de cada fold: compare com ``f1_macro`` para ver
    over/underfitting. ``roc_auc`` usa a probabilidade de ``sob_efeito``.

    Args:
        models: modelos a comparar (padrão: ``model_specs(seed)``).
        return_folds: devolve também uma linha por fold externo.

    Returns:
        Uma linha por (conjunto de sensores, modelo); com ``return_folds``,
        ``(resultados, folds)``.
    """
    y = train["target"].astype(str)
    groups = train[group_by].astype(str)
    if groups.nunique() < MIN_GROUPS:
        raise ValueError(
            f"o treino precisa de pelo menos {MIN_GROUPS} valores de {group_by} "
            f"(há {groups.nunique()}); colete mais ou use --group-by session_file"
        )
    if y.nunique() < 2:
        raise ValueError(f"o treino precisa das duas classes, sob_efeito e sem_efeito (há {sorted(y.unique())})")
    checar_sessoes_nos_grupos(train, group_by)

    labels = sorted(y.unique())
    models = models or model_specs(seed)
    n_sessions = int(train["session_file"].nunique()) if "session_file" in train.columns else None
    rows: list[dict] = []
    fold_rows: list[dict] = []
    for sensor_set in sensor_sets or list(SENSOR_SETS):
        X = train[feature_columns(sensor_set)]
        for model_name, spec in models.items():
            resultado = nested_cv_predict(spec, X, y, groups, scoring=scoring)
            folds = pd.DataFrame(resultado.folds)
            metrics = compute_metrics(y, resultado.predictions, labels)
            row = {
                "sensor_set": sensor_set,
                "model": model_name,
                "n_attempts": len(y),
                "n_groups": groups.nunique(),
                "n_sessions": n_sessions,
                **metrics,
                "roc_auc": roc_auc(y, resultado.scores if resultado.scores.notna().any() else None),
            }
            for name in [*metrics, "roc_auc"]:
                row[f"{name}_std"] = float(folds[name].std(ddof=0))
            row["f1_macro_treino"] = float(folds["f1_macro_treino"].mean())
            row["f1_macro_treino_std"] = float(folds["f1_macro_treino"].std(ddof=0))
            row["chosen_params"] = json.dumps(resultado.chosen_params, default=str)
            rows.append(row)
            fold_rows.extend({"sensor_set": sensor_set, "model": model_name, **f} for f in resultado.folds)
    results = pd.DataFrame(rows)
    if return_folds:
        return results, pd.DataFrame(fold_rows)
    return results


def train_final_model(
    train: pd.DataFrame,
    test: pd.DataFrame,
    sensor_set: str,
    model_name: str,
    group_by: str = "participant_id",
    scoring: str = "f1_macro",
    seed: int = 42,
    n_estimators: int = 100,
) -> tuple[Pipeline, dict]:
    """Treina o modelo em todo o treino e avalia uma vez no teste.

    A floresta entra sem ``class_weight`` e decide pelo ``predict`` (0,5), o
    mesmo que a inferência usa.

    Returns:
        ``(modelo, metadados)``; os metadados têm features, classes,
        hiperparâmetros, métricas de teste e matriz de confusão.
    """
    y = train["target"].astype(str)
    columns = feature_columns(sensor_set)
    spec = spec_final(model_name, seed, n_estimators)
    grade: list = []
    model, params = fit_with_search(spec, train[columns], y, train[group_by].astype(str), 5, scoring, grade)

    metadata = {
        "sensor_set": sensor_set,
        "model": model_name,
        "features": columns,
        "classes": [str(c) for c in model.classes_],
        "best_params": params,
        "grade": sorted(grade, key=lambda g: g["posicao"]),
        "n_train_attempts": len(y),
    }
    regra = model.named_steps.get("clf") if hasattr(model, "named_steps") else None
    if regra is not None and hasattr(regra, "limiar_umidade_"):
        metadata["limiar_umidade"] = float(regra.limiar_umidade_)
        metadata["limiar_mq3"] = float(regra.limiar_mq3_)
    y_test = test["target"].astype(str)
    if len(y_test):
        scores = scores_sob_efeito(model, test[columns])
        predictions = pd.Series(model.predict(test[columns]), dtype=str)
        labels = sorted(set(y) | set(y_test))
        metadata["n_test_attempts"] = len(y_test)
        metadata["test_metrics"] = compute_metrics(y_test, predictions, labels)
        auc = roc_auc(y_test, scores)
        metadata["test_metrics"]["roc_auc"] = None if np.isnan(auc) else auc  # null, não NaN, no JSON
        metadata["confusion_matrix"] = {
            "labels": labels,
            "matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
        }
    return model, metadata


def choose_best(results: pd.DataFrame, select_by: str) -> pd.Series:
    """Melhor combinação pela métrica de validação cruzada (empate: a primeira da lista)."""
    if select_by not in results.columns:
        options = [c for c in results.columns if c.startswith(("f1", "balanced", "recall", "precision"))]
        raise ValueError(f"métrica {select_by} não existe; use uma de {options}")
    candidates = results[results["model"] != "baseline"]
    return candidates.loc[candidates[select_by].astype(float).idxmax()]


def modelo_de_producao(results: pd.DataFrame, select_by: str) -> pd.Series:
    """Linha da floresta na comparação, mesmo se outro modelo tiver a métrica maior.

    O F1 da validação escolhe a floresta com peso e erra o perfume. A decisão
    de servir a floresta sem peso veio da validação deixando um arquivo de fora
    (``ml/reports/variacoes_sem_logistica.md``), não desta tabela.
    """
    if select_by not in results.columns:
        options = [c for c in results.columns if c.startswith(("f1", "balanced", "recall", "precision"))]
        raise ValueError(f"métrica {select_by} não existe; use uma de {options}")
    florestas = results[results["model"] == "random_forest"]
    if florestas.empty:
        raise ValueError("a comparação não inclui random_forest; o modelo de produção é a floresta sem peso")
    return florestas.loc[florestas[select_by].astype(float).idxmax()]


def fixar_producao(escolha: dict) -> dict:
    """O arquivo servido é a floresta sem peso, não o vencedor do F1."""
    return {**escolha, "modelo": "random_forest", "criterio_final": CRITERIO_FINAL}


def save_model(model: Pipeline, metadata: dict, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    path.with_suffix(".json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False, default=_json_default) + "\n", encoding="utf-8"
    )


def _json_default(value):
    if isinstance(value, np.generic):
        return value.item()
    return str(value)
