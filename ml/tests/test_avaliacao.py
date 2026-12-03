"""Avaliação por fold: desvio entre folds, treino vs validação, ROC e grupos sem vazamento.

As curvas vêm de ``conftest`` e não representam o sensor: os números aqui
não são desempenho real.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.splitting import apply_split, update_split
from src.train import (
    checar_sessoes_nos_grupos,
    model_specs,
    nested_cv_predict,
    run_experiment,
    scores_sob_efeito,
    train_final_model,
)
from src.features import feature_columns
from tests.conftest import make_feature_dataset


def _treino() -> pd.DataFrame:
    dataset = make_feature_dataset(n_participants=8, repetitions=2)
    split, _ = update_split(dataset, existing=None)
    return apply_split(dataset, split)[0]


def test_nested_cv_guarda_metricas_de_cada_fold_e_probabilidades():
    train = _treino()
    spec = model_specs(n_estimators=5)["knn"]
    X = train[feature_columns("mq3")]
    resultado = nested_cv_predict(spec, X, train["target"], train["participant_id"], n_outer=4)

    assert len(resultado.folds) == 4
    for fold in resultado.folds:
        assert {"fold", "n_validacao", "f1_macro", "f1_macro_treino", "recall_sob_efeito"} <= set(fold)
        assert 0.0 <= fold["f1_macro_treino"] <= 1.0
    assert resultado.predictions.index.equals(train.index)
    assert resultado.scores.between(0, 1).all()


def test_baseline_sem_probabilidade_util_nao_gera_auc():
    train = _treino()
    results = run_experiment(train, sensor_sets=["mq3"], models={"baseline": model_specs()["baseline"]})
    assert np.isnan(results.loc[0, "roc_auc"]) or results.loc[0, "roc_auc"] == pytest.approx(0.5)


def test_experimento_tem_desvio_entre_folds_e_f1_de_treino():
    train = _treino()
    results, folds = run_experiment(
        train, sensor_sets=["mq3"], models=model_specs(n_estimators=5), return_folds=True
    )

    for coluna in ("f1_macro_std", "balanced_accuracy_std", "recall_sob_efeito_std", "f1_macro_treino", "roc_auc"):
        assert coluna in results.columns
    assert (results["f1_macro_std"] >= 0).all()
    assert set(folds["model"]) == set(model_specs())
    assert {"sensor_set", "model", "fold", "f1_macro", "f1_macro_treino"} <= set(folds.columns)
    media = folds.groupby("model")["f1_macro_treino"].mean()
    assert results.set_index("model")["f1_macro_treino"].to_dict() == pytest.approx(media.to_dict())


def test_sessao_partida_entre_grupos_e_recusada():
    """Amostras da mesma sessão compartilham leituras: não podem cair em grupos diferentes."""
    train = _treino()
    checar_sessoes_nos_grupos(train, "participant_id")
    checar_sessoes_nos_grupos(train, "session_file")

    sessao = train["session_file"].iloc[0]
    vizinha = train.iloc[[0]].assign(attempt_id="amostra_vizinha", participant_id="outra_pessoa")
    quebrado = pd.concat([train, vizinha], ignore_index=True)
    with pytest.raises(ValueError, match=sessao):
        checar_sessoes_nos_grupos(quebrado, "participant_id")
    with pytest.raises(ValueError, match=sessao):
        run_experiment(quebrado, sensor_sets=["mq3"], models={"baseline": model_specs()["baseline"]})


def test_modelo_final_tem_auc_no_teste_quando_ha_probabilidade():
    dataset = make_feature_dataset(n_participants=8, repetitions=2)
    split, _ = update_split(dataset, existing=None)
    train, test = apply_split(dataset, split)
    model, metadata = train_final_model(train, test, "mq3", "knn")

    assert 0.0 <= metadata["test_metrics"]["roc_auc"] <= 1.0
    scores = scores_sob_efeito(model, test[feature_columns("mq3")])
    assert scores is not None and len(scores) == len(test)


def _grupos_de_uma_classe(n_sob: int = 4, n_sem: int = 8) -> pd.DataFrame:
    """Como os dados reais: cada arquivo (grupo) tem uma classe só, e há menos arquivos de bebida."""
    train = _treino().reset_index(drop=True)
    sob = train["target"] == "sob_efeito"
    ordem = train.groupby("target").cumcount()
    train["grupo"] = np.where(sob, "sob_" + (ordem % n_sob).astype(str), "sem_" + (ordem % n_sem).astype(str))
    return train


def test_cada_fold_externo_valida_com_as_duas_classes():
    """Com GroupKFold, um fold só de sem_efeito dá F1 macro 0,5 mesmo acertando tudo."""
    train = _grupos_de_uma_classe()
    spec = model_specs(n_estimators=5)["knn"]
    resultado = nested_cv_predict(spec, train[feature_columns("mq3")], train["target"], train["grupo"], n_outer=4)

    for fold in resultado.folds:
        assert fold["n_sob_efeito_validacao"] > 0, fold
        assert fold["n_sem_efeito_validacao"] > 0, fold


def test_folds_mantem_cada_grupo_inteiro_de_um_lado():
    from src.train import divisor_por_grupo

    train = _grupos_de_uma_classe()
    for idx_treino, idx_validacao in divisor_por_grupo(4).split(train, train["target"], train["grupo"]):
        assert not set(train["grupo"].iloc[idx_treino]) & set(train["grupo"].iloc[idx_validacao])


def test_grade_do_knn_cabe_no_menor_treino():
    from src.train import grade_que_cabe

    grade = {"clf__n_neighbors": [5, 15, 31], "clf__weights": ["uniform"]}
    assert grade_que_cabe(grade, 20)["clf__n_neighbors"] == [5, 15]
    assert grade_que_cabe(grade, 4)["clf__n_neighbors"] == [4]
    assert grade_que_cabe({"clf__max_depth": [3]}, 2) == {"clf__max_depth": [3]}


def test_toda_validacao_tem_as_duas_classes_com_arquivos_de_tamanhos_reais():
    """Tamanhos como os do treino real (02/12): StratifiedGroupKFold deixou um fold sem bebida."""
    from src.train import divisor_por_grupo

    tamanhos = {
        "sob_a": 5, "sob_b": 34, "sob_c": 45, "sob_d": 44,
        "sem_a": 1, "sem_b": 2, "sem_c": 7724, "sem_d": 108, "sem_e": 31, "sem_f": 1330, "sem_g": 31, "sem_h": 102,
    }
    grupos = pd.Series([g for g, n in tamanhos.items() for _ in range(n)])
    y = grupos.map(lambda g: "sob_efeito" if g.startswith("sob") else "sem_efeito")
    X = pd.DataFrame({"x": range(len(y))})

    folds = list(divisor_por_grupo(4).split(X, y, grupos))
    assert len(folds) == 4
    for idx_treino, idx_validacao in folds:
        assert set(y.iloc[idx_validacao]) == {"sob_efeito", "sem_efeito"}
        assert not set(grupos.iloc[idx_treino]) & set(grupos.iloc[idx_validacao])
    assert sorted(i for _, v in folds for i in v) == list(range(len(y)))
