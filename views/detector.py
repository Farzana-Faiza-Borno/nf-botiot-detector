"""Detector page: header, sidebar settings and the two tabs (which live in components/)."""
import os

import pandas as pd
import streamlit as st

import ui
from components import batch_csv, single_flow
from detector.model import load_metrics
from detector.preprocess import RAW_FEATURES

art, available = ui.ensure_ready()

# ---------- sidebar ----------
task_labels = {"multiclass": "Which attack type?", "binary": "Benign or attack?"}
tasks = [t for t in ("multiclass", "binary") if t in available]
st.sidebar.markdown("### Detector settings")
task = st.sidebar.radio("What should the model decide?", tasks, format_func=lambda t: task_labels.get(t, t),
                        help="'Which attack type?' names the attack (DDoS, DoS, ...). "
                             "'Benign or attack?' only says whether the traffic is malicious.")
model_name = st.sidebar.selectbox("Model", available[task])
metrics = load_metrics(ui.MODELS_DIR, model_name, task)
if metrics:
    st.sidebar.markdown("**How good is this model?**")
    st.sidebar.caption("Scores measured on the held-out test set during training.")
    for k, name in (("accuracy", "Accuracy"), ("f1", "F1 score"), ("auc_roc", "AUC-ROC")):
        if metrics.get(k) is not None:
            st.sidebar.metric(name, f"{metrics[k]:.4f}")
classes = list(art["attack_classes"]) if task == "multiclass" else ["Benign", "Attack"]
try:
    model = ui.get_model(model_name, task)
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load **{model_name}** ({task}): `{type(e).__name__}: {str(e)[:160]}`\n\n{ui.HELP_BROKEN}\n\n"
             "Pick another model in the sidebar to keep going.")
    st.stop()

ui.html("<div class='page-title'>🔍 Detector</div>"
        "<div class='page-sub'>Check one network flow, or upload a whole CSV. Use the sidebar to choose the model.</div>")

samples = pd.read_csv(ui.SAMPLES) if os.path.exists(ui.SAMPLES) else pd.DataFrame(columns=RAW_FEATURES)
tab_single, tab_batch = st.tabs(["🔍  Check one flow", "📄  Check many flows (CSV)"])
with tab_single:
    single_flow.render(art, available, task, model, model_name, samples)
with tab_batch:
    batch_csv.render(art, task, model, classes, samples)
