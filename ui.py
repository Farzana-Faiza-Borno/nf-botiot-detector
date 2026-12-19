"""Shared look, helpers and cached loaders used by every page."""
import json
import os

import pandas as pd
import streamlit as st

from detector.model import list_models, load_model
from detector.preprocess import load_artifacts, missing_artifacts

ROOT = os.path.dirname(os.path.abspath(__file__))
ART_DIR, MODELS_DIR = os.path.join(ROOT, "artifacts"), os.path.join(ROOT, "models")
SAMPLES = os.path.join(ROOT, "data", "sample_flows.csv")
RESULTS_DIR = os.path.join(ROOT, "data", "results")

COLORS = {"Benign": "#22c55e", "DDoS": "#ef4444", "DoS": "#f97316", "Reconnaissance": "#eab308",
          "Theft": "#a855f7", "Attack": "#ef4444"}
ICONS = {"Benign": "✅", "DDoS": "🌊", "DoS": "⚡", "Reconnaissance": "🔭", "Theft": "🗝️"}
ABOUT = {
    "Benign": "Normal traffic, nothing suspicious.",
    "Attack": "Malicious traffic (the binary model does not say which type).",
    "DDoS": "Distributed denial of service: many sources flood a target to knock it offline.",
    "DoS": "Denial of service: a single source floods a target with traffic.",
    "Reconnaissance": "Scanning or probing the network to discover devices and open services.",
    "Theft": "Data theft: stealing information from devices (e.g. keylogging, exfiltration).",
}
HELP_BROKEN = ("This usually means the model file was damaged when it was copied, or your `xgboost` / `lightgbm` / "
               "`catboost` / `scikit-learn` version differs from the one used for training. Re-copy the file from the "
               "original download, and run `python -m pip install -U -r requirements.txt`.")


def actual_for(value, task):
    """The true label in the form the chosen task predicts (multiclass keeps it, binary collapses attacks)."""
    return value if task == "multiclass" else ("Benign" if value == "Benign" else "Attack")


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def ensure_ready():
    """Stop with a helpful message if artifacts/models are missing, else return (artifacts, available models)."""
    missing, available = missing_artifacts(ART_DIR), list_models(MODELS_DIR)
    if missing or not available:
        st.error("The app is missing files from the training notebooks.")
        if missing:
            st.write("Copy these from the Notebook 1 output (`nb1_source_preprocessed/`) into `artifacts/`:")
            st.code("\n".join(missing))
        if not available:
            st.write("Copy at least one trained model (e.g. `LightGBM__multiclass.joblib`) into `models/`.")
        st.stop()
    return get_artifacts(), available


@st.cache_resource
def get_artifacts():
    return load_artifacts(ART_DIR)


@st.cache_resource
def get_model(name, task):
    return load_model(MODELS_DIR, name, task)


METRICS = ["accuracy", "balanced_accuracy", "precision", "recall", "f1", "mcc"]


@st.cache_data
def results_table():
    """Test-set results of every model family trained in the notebooks, in one table."""
    rows = []
    path = os.path.join(MODELS_DIR, "all_results.json")
    if os.path.exists(path):
        for key, v in json.load(open(path)).items():
            name, task = key.split("__")
            test = v.get("test", {})
            rows.append({"Family": "Classic ML", "Model": name.replace("_", " "), "Task": task,
                         **{m: test.get(m) for m in METRICS}})
    for fname, family in (("dl_results_summary.csv", "Deep learning"),
                          ("advanced_models_results_summary.csv", "Transformers")):
        p = os.path.join(RESULTS_DIR, fname)
        if os.path.exists(p):
            d = pd.read_csv(p)
            d = d[d["split"] == "test"]
            for _, r in d.iterrows():
                rows.append({"Family": family, "Model": str(r["model"]).replace("_", " "), "Task": r["task"],
                             **{m: r[m] for m in METRICS}})
    return pd.DataFrame(rows)
