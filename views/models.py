"""Model results page: how every trained model scored on the test set."""
import altair as alt
import streamlit as st

import ui

FAMILY_COLORS = {"Classic ML": "#38bdf8", "Deep learning": "#a78bfa", "Transformers": "#f472b6"}
METRIC_NAMES = {"f1": "F1 score (macro)", "accuracy": "Accuracy", "balanced_accuracy": "Balanced accuracy",
                "precision": "Precision", "recall": "Recall", "mcc": "MCC"}

ui.html("<div class='page-title'>📊 Model results</div>"
        "<div class='page-sub'>How every model we trained scored on the held-out test set.</div>")
res = ui.results_table()
if res.empty:
    st.info("No result files found in `models/all_results.json` and `data/results/`.")
    st.stop()

c1, c2 = st.columns([1, 1])
task = c1.segmented_control("Task", ["multiclass", "binary"], default="multiclass",
                            format_func=lambda t: "Which attack type?" if t == "multiclass" else "Benign or attack?")
metric = c2.selectbox("Metric", list(METRIC_NAMES), format_func=METRIC_NAMES.get)
task = task or "multiclass"
d = res[res["Task"] == task].dropna(subset=[metric]).sort_values(metric, ascending=False)

best = d.iloc[0]
st.success(f"🏆 Best on **{METRIC_NAMES[metric]}**: **{best['Model']}** ({best['Family']}) with **{best[metric]:.4f}**")
lo = max(0.0, float(d[metric].min()) - 0.03) if metric != "mcc" else 0.0
order = list(d["Model"])
base = alt.Chart(d).encode(y=alt.Y("Model:N", sort=order, title=None, axis=alt.Axis(labelLimit=200, labelOverlap=False)))
bars = base.mark_bar(cornerRadiusEnd=4).encode(
    x=alt.X(f"{metric}:Q", title=METRIC_NAMES[metric], scale=alt.Scale(domain=[lo, 1.0], clamp=True)),
    color=alt.Color("Family:N", scale=alt.Scale(domain=list(FAMILY_COLORS), range=list(FAMILY_COLORS.values())),
                    legend=alt.Legend(orient="top", title=None)),
    tooltip=["Model", "Family", alt.Tooltip(f"{metric}:Q", format=".4f")])
text = base.mark_text(align="left", dx=4, color="#e5e7eb", fontSize=11).encode(
    x=alt.X(f"{metric}:Q"), text=alt.Text(f"{metric}:Q", format=".3f"))
st.altair_chart((bars + text).properties(height=28 * len(d) + 40, width="container"), width="stretch")

with st.expander("How to read these numbers", expanded=False):
    st.markdown(
        "- **Accuracy**: share of flows classified correctly. It looks high even for weak models because a few classes "
        "(e.g. DDoS, DoS) make up most of the data.\n"
        "- **F1 (macro)**: the average of each class's F1, so a rare class like *Theft* counts as much as a big one. "
        "This is the fairer score for the attack-type task.\n"
        "- **Balanced accuracy**: average recall per class.\n"
        "- **MCC**: a single correlation-style score from -1 to 1 that stays honest on imbalanced data.\n"
        "- The training data was rebalanced (rare classes were oversampled), the transformer models were trained on a "
        "1.5M-row subset, and Random Forest / Linear SVM are scored here but not offered in the detector.")

st.markdown("##### All results")
table = d[["Family", "Model"] + [m for m in METRIC_NAMES if m in d.columns]].rename(columns=METRIC_NAMES)
st.dataframe(table, hide_index=True, width="stretch",
             column_config={v: st.column_config.NumberColumn(v, format="%.4f") for v in METRIC_NAMES.values()})
st.download_button("⬇ Download results (CSV)", res.to_csv(index=False).encode(), "model_results.csv", "text/csv")
