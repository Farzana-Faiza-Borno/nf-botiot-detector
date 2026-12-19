"""Find and run the trained scikit-learn-style models (.joblib) saved by the ML notebooks."""
import glob
import json
import os

import joblib
import numpy as np
import pandas as pd

BINARY_CLASSES = ["Benign", "Attack"]
# Linear_SVM (SGDClassifier, hinge loss) has no predict_proba, so the app cannot show a confidence for it.
NOT_SUPPORTED = {"Linear_SVM"}


def list_models(models_dir):
    """{task: [model names]} from files named  <ModelName>__<task>.joblib"""
    found = {}
    for path in sorted(glob.glob(os.path.join(models_dir, "*__*.joblib"))):
        name, task = os.path.basename(path)[:-len(".joblib")].split("__")
        if name in NOT_SUPPORTED:
            continue
        found.setdefault(task, []).append(name)
    return found


def load_model(models_dir, name, task):
    return joblib.load(os.path.join(models_dir, f"{name}__{task}.joblib"))


def load_metrics(models_dir, name, task):
    path = os.path.join(models_dir, "all_results.json")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f).get(f"{name}__{task}", {}).get("test")


def predict(model, X, task, attack_classes):
    """Return (labels, probabilities DataFrame) for a feature matrix."""
    names = BINARY_CLASSES if task == "binary" else sorted(attack_classes)
    proba = np.asarray(model.predict_proba(X), dtype=float)
    bad = ~np.isfinite(proba).all(axis=1)
    if bad.any():  # e.g. Logistic Regression: every one-vs-rest score is hugely negative -> 0/0 = NaN
        proba[bad] = _softmax_of_scores(model, X.iloc[np.where(bad)[0]], proba.shape[1])
    cols = [names[int(i)] for i in model.classes_]
    proba = pd.DataFrame(proba, columns=cols)
    return proba.idxmax(axis=1).to_numpy(), proba


def _softmax_of_scores(model, X, n_classes):
    """Stable probabilities from the raw decision scores; uniform if the model has none."""
    if not hasattr(model, "decision_function"):
        return np.full((len(X), n_classes), 1.0 / n_classes)
    z = np.asarray(model.decision_function(X), dtype=float)
    if z.ndim == 1:
        z = np.column_stack([-z, z])
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)
