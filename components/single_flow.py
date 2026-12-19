"""The "Check one flow" tab: pick or edit one NetFlow record and classify it."""
import pandas as pd
import streamlit as st

import ui
from components.charts import prob_chart
from detector.model import predict
from detector.preprocess import RAW_FEATURES, build_features

GROUPS = {
    "Connection": [("L4_SRC_PORT", "Source port", ""), ("L4_DST_PORT", "Destination port", ""),
                   ("PROTOCOL", "Protocol", "6 = TCP, 17 = UDP, 1 = ICMP"),
                   ("L7_PROTO", "Application protocol", "nDPI protocol id, e.g. 7 = HTTP, 188 = MQTT-like IoT traffic")],
    "Traffic": [("IN_BYTES", "Bytes in", ""), ("IN_PKTS", "Packets in", ""), ("OUT_BYTES", "Bytes out", ""),
                ("OUT_PKTS", "Packets out", ""), ("FLOW_DURATION_MILLISECONDS", "Duration (ms)", "")],
    "TCP flags": [("TCP_FLAGS", "All flags", "Bit mask of the flags seen"),
                  ("CLIENT_TCP_FLAGS", "Client flags", ""), ("SERVER_TCP_FLAGS", "Server flags", "")],
    "TTL": [("MIN_TTL", "Min TTL", ""), ("MAX_TTL", "Max TTL", "")],
}
KEY_FIELDS = [f for fields in GROUPS.values() for f, _, _ in fields]

def render(art, available, task, model, model_name, samples):
    c1, c2 = st.columns([4, 1], vertical_alignment="bottom")
    idx = c1.selectbox("1 · Pick an example flow (real rows from the dataset)", range(max(len(samples), 1)),
                       format_func=lambda i: f"Example {i + 1}")
    go = c2.button("🔍 Analyse flow", type="primary", width="stretch")
    base = pd.to_numeric((samples.iloc[idx] if len(samples) else pd.Series(dtype=float)).reindex(RAW_FEATURES),
                         errors="coerce").fillna(0)
    result_box = st.container()

    st.markdown("**2 · Look at the flow, and change anything you like**")
    vals = {}
    for col, (title, fields) in zip(st.columns(len(GROUPS)), GROUPS.items()):
        with col:
            st.caption(title.upper())
            for f, label, hint in fields:
                vals[f] = st.number_input(label, value=float(base[f]), step=1.0, key=f"{f}__{idx}", help=hint or None,
                                          format="%g" if f == "L7_PROTO" else "%.0f")
    other = [c for c in RAW_FEATURES if c not in KEY_FIELDS]
    with st.expander(f"Advanced: the other {len(other)} fields"):
        st.caption("Many of these are 0 on purpose: they only apply to some kinds of traffic (TCP window sizes, ICMP, "
                   "DNS and FTP fields are 0 for a flow that uses none of them). Nothing is removed. These are the same "
                   "values the models were trained on.")
        ed = st.data_editor(pd.DataFrame({"field": other, "value": [float(base[c]) for c in other]}),
                            hide_index=True, disabled=["field"], height=320, width="stretch", key=f"adv_{idx}")
        vals.update(dict(zip(ed["field"], ed["value"])))

    with result_box:
        if not go:
            st.info("Choose an example (or edit its values below), then press **Analyse flow**.")
        else:
            raw = pd.DataFrame([vals])[RAW_FEATURES]
            X = build_features(raw, art)
            labels, proba = predict(model, X, task, art["attack_classes"])
            label, conf = labels[0], float(proba.iloc[0].max())
            with st.container(border=True):
                left, right = st.columns([3, 2])
                with left:
                    if label == "Benign":
                        st.success(f"### ✅ Benign\n{ui.ABOUT['Benign']}")
                    else:
                        st.error(f"### 🚨 {label}\n{ui.ABOUT[label]}")
                    m1, m2 = st.columns(2)
                    m1.metric("Confidence", f"{conf:.1%}", help="How sure the model is about its answer.")
                    unchanged = len(samples) and all(abs(vals[c] - float(base[c])) < 1e-9 for c in RAW_FEATURES)
                    if unchanged and "Attack" in samples.columns:
                        truth = ui.actual_for(samples.iloc[idx]["Attack"], task)
                        m2.metric("Real label", truth, "✔ correct" if truth == label else "✘ wrong",
                                  delta_color="normal" if truth == label else "inverse")
                with right:
                    st.caption("Probability the model gives each class")
                    prob_chart(proba.iloc[0])
            rows, broken = [], []
            for name in available[task]:
                try:
                    lab, p = predict(ui.get_model(name, task), X, task, art["attack_classes"])
                    rows.append({"Model": name, "Prediction": lab[0], "Confidence": float(p.iloc[0].max())})
                except Exception as e:  # noqa: BLE001  one broken model file must not break the page
                    rows.append({"Model": name, "Prediction": "⚠ could not load", "Confidence": None})
                    broken.append(f"{name}: {type(e).__name__}: {str(e)[:100]}")
            comp = pd.DataFrame(rows)
            agree = int((comp["Prediction"] == label).sum())
            with st.expander(f"What do the other models say?  ({agree} of {len(comp)} agree with {model_name})"):
                st.dataframe(comp, hide_index=True, width="stretch",
                             column_config={"Confidence": st.column_config.ProgressColumn(
                                 "Confidence", min_value=0.0, max_value=1.0, format="percent")})
                if broken:
                    st.warning("Some models could not be loaded and were skipped.\n\n" + ui.HELP_BROKEN
                               + "\n\n" + "\n".join(f"- `{b}`" for b in broken))
