"""The "Check many flows (CSV)" tab: classify every row of an uploaded file."""
import pandas as pd
import streamlit as st

import ui
from components.charts import count_chart
from detector.model import predict
from detector.preprocess import RAW_FEATURES, build_features

MAX_BATCH_ROWS = 50_000
TABLE_FIELDS = ["L4_SRC_PORT", "L4_DST_PORT", "PROTOCOL", "IN_BYTES", "IN_PKTS", "OUT_BYTES", "OUT_PKTS",
                "FLOW_DURATION_MILLISECONDS"]


def render(art, task, model, classes, samples):
    st.markdown("Upload a CSV where **each row is one network flow**, with the dataset's column names. "
                "You get one prediction per row, a summary, and a file you can download.")
    d1, d2 = st.columns([1, 1])
    d1.download_button("⬇ Download an example CSV (25 real flows)", samples.to_csv(index=False).encode(),
                       "example_flows.csv", "text/csv", width="stretch")
    if d2.button("▶ Try it with the 25 example flows", width="stretch"):
        st.session_state["use_sample"] = True
    up = st.file_uploader("CSV file", type="csv")
    if up is not None:
        st.session_state["use_sample"] = False
    df = None
    if up is not None:
        df = pd.read_csv(up, nrows=MAX_BATCH_ROWS)
    elif st.session_state.get("use_sample"):
        df = samples.copy()
    if df is not None:
        df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
        present = [c for c in RAW_FEATURES if c in df.columns]
        if not present:
            st.error("None of the expected columns were found, so nothing can be predicted. "
                     "Download the example CSV above to see the format.")
            st.stop()
        if len(present) < len(RAW_FEATURES):
            gone = [c for c in RAW_FEATURES if c not in df.columns]
            st.warning(f"Your file has only **{len(present)} of the {len(RAW_FEATURES)}** columns the models were trained on. "
                       f"The other {len(gone)} are filled with 0, which is not realistic, so these predictions can be "
                       f"unreliable (for example, attacks may be labelled Benign).")
            with st.expander("Which columns are missing?"):
                st.write(", ".join(gone))
        labels, proba = predict(model, build_features(df, art), task, art["attack_classes"])
        out = pd.DataFrame({"Row": range(1, len(df) + 1), "Prediction": labels,
                            "Confidence": proba.max(axis=1).to_numpy()})
        out = pd.concat([out, df.reset_index(drop=True)], axis=1)
        n_attack = int((out["Prediction"] != "Benign").sum())

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Flows analysed", f"{len(out):,}")
        k2.metric("Attacks found", f"{n_attack:,}", f"{n_attack / len(out):.0%} of flows", delta_color="off")
        k3.metric("Benign", f"{len(out) - n_attack:,}")
        k4.metric("Average confidence", f"{out['Confidence'].mean():.1%}")
        st.markdown("##### Predictions by class")
        count_chart(out["Prediction"].value_counts().reindex(classes, fill_value=0), classes)

        st.markdown("##### Result for every flow")
        st.caption("**Confidence** = how sure the model is about that row's prediction. "
                   "The columns after it are the first fields from your file.")
        show_all = st.checkbox("Show all columns")
        shown = out if show_all else out[["Row", "Prediction", "Confidence"] + [c for c in TABLE_FIELDS if c in out.columns]]
        st.dataframe(shown.head(1000), hide_index=True, width="stretch",
                     column_config={"Confidence": st.column_config.ProgressColumn(
                         "Confidence", min_value=0.0, max_value=1.0, format="percent")})

        truth = None
        if "Attack" in df.columns:
            truth = df["Attack"].map(lambda v: ui.actual_for(v, task))
        elif "Label" in df.columns and task == "binary":
            truth = df["Label"].map(lambda v: "Benign" if v == 0 else "Attack")
        if truth is not None:
            acc = float((truth.to_numpy() == out["Prediction"].to_numpy()).mean())
            with st.expander(f"Your file has the true labels: the model got {acc:.1%} right", expanded=True):
                st.caption("Rows = what the flow really was, columns = what the model predicted.")
                st.dataframe(pd.crosstab(truth.rename("Real"), out["Prediction"].rename("Predicted")), width="stretch")
        st.download_button("⬇ Download predictions (CSV)", out.to_csv(index=False).encode(), "predictions.csv",
                           "text/csv", type="primary")
