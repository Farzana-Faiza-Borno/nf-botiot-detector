"""Landing page."""
import math
import os

import streamlit as st
import streamlit.components.v1 as components

import ui

res = ui.results_table()
n_models = int(res["Model"].nunique()) if len(res) else 0
with open(os.path.join(ui.ROOT, "assets", "hero.html"), encoding="utf-8") as f:
    hero = f.read().replace("{{N_MODELS}}", str(n_models))
if hasattr(st, "iframe"):  # newer Streamlit; components.html is being removed
    st.iframe(hero, height=440)
else:
    components.html(hero, height=440)

b1, b2, _ = st.columns([1.3, 1.3, 3])
if b1.button("🚀  Launch the detector", type="primary", width="stretch"):
    st.switch_page("views/detector.py")
if b2.button("📊  See model results", width="stretch"):
    st.switch_page("views/models.py")


def stat(value, label, sub):
    return f"<div class='stat'><div class='v'>{value}</div><div class='l'>{label}</div><div class='s'>{sub}</div></div>"


cards = []
if len(res):
    for task, label, sub in (("multiclass", "accuracy · attack type", "5-class test set"),
                             ("binary", "accuracy · benign vs attack", "2-class test set")):
        d = res[res["Task"] == task]
        best = d.loc[d["f1"].idxmax()]
        shown_acc = math.floor(best["accuracy"] * 10000) / 100  # truncate, never round up to a fake-looking 100%
        cards.append(stat(f"{shown_acc:.2f}%", label, f"best overall: {best['Model']}"))
cards.append(stat(str(n_models), "models trained", "classic ML · deep learning · transformers"))
cards.append(stat("89", "engineered features", "built from 41 raw NetFlow fields"))
ui.html("<div class='stats'>" + "".join(cards) + "</div>")

ui.html("<div class='sec-title'>What it can tell apart</div>"
        "<div class='sec-sub'>Every network flow is assigned to one of five classes.</div>")
ui.html("<div class='classes'>" + "".join(
    f"<div class='cls' style='--c:{ui.COLORS[c]}'><div class='i'>{ui.ICONS[c]}</div><div class='n'>{c}</div>"
    f"<div class='d'>{ui.ABOUT[c]}</div></div>" for c in ("Benign", "DDoS", "DoS", "Reconnaissance", "Theft")) + "</div>")

ui.html("<div class='sec-title'>How it works</div>"
        "<div class='sec-sub'>From one row of network data to a verdict in a fraction of a second.</div>")
steps = [("NetFlow record", "One row summarising a connection: ports, protocol, bytes, packets, duration, TCP flags…"),
         ("Preprocessing", "Log transforms, port and protocol encoding and scaling turn the 41 raw fields into 89 model inputs."),
         ("Classifier", "Pick any of the trained models: LightGBM, XGBoost, CatBoost, Decision Tree and more."),
         ("Verdict", "The attack type (or benign) plus how confident the model is, and what the other models say.")]
ui.html("<div class='steps'>" + "".join(
    f"<div class='step'><div class='num'>{i}</div><div class='t'>{t}</div><div class='d'>{d}</div></div>"
    for i, (t, d) in enumerate(steps, 1)) + "</div>")
ui.html("<div class='foot'>Trained on the NF-BoT-IoT-v2 dataset · university course project · a demo, not a production security tool</div>")
