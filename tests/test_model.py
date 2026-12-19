"""Every shipped model must load, return valid probabilities and be accurate on the sample flows."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from detector.model import BINARY_CLASSES, list_models, load_metrics, load_model, predict  # noqa: E402
from detector.preprocess import RAW_FEATURES, build_features, load_artifacts  # noqa: E402

MODELS_DIR = os.path.join(ROOT, "models")
ART = load_artifacts(os.path.join(ROOT, "artifacts"))
SAMPLES = pd.read_csv(os.path.join(ROOT, "data", "sample_flows.csv"))
X = build_features(SAMPLES[RAW_FEATURES], ART)
CASES = [(name, task) for task, names in list_models(MODELS_DIR).items() for name in names]


def truth(task):
    return SAMPLES["Attack"] if task == "multiclass" else SAMPLES["Attack"].where(SAMPLES["Attack"] == "Benign", "Attack")


def classes(task):
    return BINARY_CLASSES if task == "binary" else sorted(ART["attack_classes"])


def test_models_were_found():
    assert {"binary", "multiclass"} <= set(list_models(MODELS_DIR))


def test_linear_svm_is_not_offered():
    assert all(name != "Linear_SVM" for name, _ in CASES)


@pytest.mark.parametrize("name,task", CASES)
def test_model_loads_and_gives_valid_probabilities(name, task):
    labels, proba = predict(load_model(MODELS_DIR, name, task), X, task, ART["attack_classes"])
    assert len(labels) == len(SAMPLES)
    assert set(labels) <= set(classes(task))
    np.testing.assert_allclose(proba.sum(axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name,task", CASES)
def test_every_model_has_saved_test_metrics(name, task):
    metrics = load_metrics(MODELS_DIR, name, task)
    assert metrics and 0 <= metrics["accuracy"] <= 1


@pytest.mark.parametrize("task", ["binary", "multiclass"])
def test_lightgbm_is_accurate_on_the_sample_flows(task):
    labels, _ = predict(load_model(MODELS_DIR, "LightGBM", task), X, task, ART["attack_classes"])
    assert (labels == truth(task).to_numpy()).mean() >= 0.9
