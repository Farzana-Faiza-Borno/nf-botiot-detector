"""Turn RAW NF-BoT-IoT-v2 flow rows into the model-ready feature matrix.

This mirrors Notebook 1 (notebooks/01_preprocessing.ipynb) step by step, but instead of
re-deriving things from the data it reuses the artifacts that notebook saved
(scalers, top-K L7 protocols, port buckets, final feature list), so a single flow
is transformed exactly like the training data was.
"""
import json
import os

import joblib
import numpy as np
import pandas as pd

RAW_FEATURES = [
    "L4_SRC_PORT", "L4_DST_PORT", "PROTOCOL", "L7_PROTO", "IN_BYTES", "IN_PKTS",
    "OUT_BYTES", "OUT_PKTS", "TCP_FLAGS", "CLIENT_TCP_FLAGS", "SERVER_TCP_FLAGS",
    "FLOW_DURATION_MILLISECONDS", "DURATION_IN", "DURATION_OUT", "MIN_TTL", "MAX_TTL",
    "LONGEST_FLOW_PKT", "SHORTEST_FLOW_PKT", "MIN_IP_PKT_LEN", "MAX_IP_PKT_LEN",
    "SRC_TO_DST_SECOND_BYTES", "DST_TO_SRC_SECOND_BYTES", "RETRANSMITTED_IN_BYTES",
    "RETRANSMITTED_IN_PKTS", "RETRANSMITTED_OUT_BYTES", "RETRANSMITTED_OUT_PKTS",
    "SRC_TO_DST_AVG_THROUGHPUT", "DST_TO_SRC_AVG_THROUGHPUT", "NUM_PKTS_UP_TO_128_BYTES",
    "NUM_PKTS_128_TO_256_BYTES", "NUM_PKTS_256_TO_512_BYTES", "NUM_PKTS_512_TO_1024_BYTES",
    "NUM_PKTS_1024_TO_1514_BYTES", "TCP_WIN_MAX_IN", "TCP_WIN_MAX_OUT", "ICMP_TYPE",
    "ICMP_IPV4_TYPE", "DNS_QUERY_ID", "DNS_QUERY_TYPE", "DNS_TTL_ANSWER",
    "FTP_COMMAND_RET_CODE",
]

TCP_FLAG_BITS = [("FIN", 1), ("SYN", 2), ("RST", 4), ("PSH", 8), ("ACK", 16), ("URG", 32)]
TCP_FLAG_SOURCE_COLS = {"TCP_FLAGS": "FLOW", "CLIENT_TCP_FLAGS": "CLIENT", "SERVER_TCP_FLAGS": "SERVER"}
VALIDITY_SOURCE_COLS = ["ICMP_TYPE", "ICMP_IPV4_TYPE", "DNS_QUERY_ID", "DNS_QUERY_TYPE",
                        "DNS_TTL_ANSWER", "FTP_COMMAND_RET_CODE"]
LOG_TRANSFORM_COLS = [
    "IN_BYTES", "OUT_BYTES", "IN_PKTS", "OUT_PKTS", "FLOW_DURATION_MILLISECONDS",
    "DURATION_IN", "DURATION_OUT", "SRC_TO_DST_SECOND_BYTES", "DST_TO_SRC_SECOND_BYTES",
    "SRC_TO_DST_AVG_THROUGHPUT", "DST_TO_SRC_AVG_THROUGHPUT", "RETRANSMITTED_IN_BYTES",
    "RETRANSMITTED_IN_PKTS", "RETRANSMITTED_OUT_BYTES", "RETRANSMITTED_OUT_PKTS",
]

ARTIFACT_FILES = [
    "feature_names.json", "scaler_column_groups.json", "robust_scaler.joblib",
    "standard_scaler.joblib", "l7_proto_top_k_categories.json", "port_bucket_scheme.json",
    "attack_classes.json",
]


def missing_artifacts(artifacts_dir):
    return [f for f in ARTIFACT_FILES if not os.path.exists(os.path.join(artifacts_dir, f))]


def load_artifacts(artifacts_dir):
    def _json(name):
        with open(os.path.join(artifacts_dir, name)) as f:
            return json.load(f)
    return {
        "feature_names": _json("feature_names.json"),
        "groups": _json("scaler_column_groups.json"),
        "l7_top": _json("l7_proto_top_k_categories.json")["categories"],
        "ports": _json("port_bucket_scheme.json"),
        "attack_classes": _json("attack_classes.json"),
        "robust": joblib.load(os.path.join(artifacts_dir, "robust_scaler.joblib")),
        "standard": joblib.load(os.path.join(artifacts_dir, "standard_scaler.joblib")),
    }


def _safe_ratio(numer, denom):
    return (numer / denom.replace(0, np.nan)).fillna(0)


def _suffix_value(name, prefix):
    """'L7PROTO_5' / 'L7PROTO_5.0' / 'PROTOCOL_-1' -> float, else None."""
    try:
        return float(name[len(prefix):])
    except ValueError:
        return None


def build_features(raw, art):
    """raw: DataFrame with (a subset of) RAW_FEATURES -> scaled float32 DataFrame in training column order."""
    df = raw.copy()
    for c in RAW_FEATURES:                      # missing raw columns behave like 0 (not measured)
        if c not in df.columns:
            df[c] = 0
    df = df[RAW_FEATURES].apply(pd.to_numeric, errors="coerce").fillna(0)
    df = df.reset_index(drop=True)

    eng = pd.DataFrame(index=df.index)

    # Cell 5: TCP flag bitmasks -> binary flags
    for src, prefix in TCP_FLAG_SOURCE_COLS.items():
        vals = df[src].astype("int64")
        for flag, bit in TCP_FLAG_BITS:
            eng[f"{prefix}_{flag}"] = ((vals & bit) > 0).astype("int8")

    # Cell 8: "zero means N/A" validity flags (the raw columns themselves stay as features)
    for c in VALIDITY_SOURCE_COLS:
        eng[c] = df[c]
        eng[f"{c}_VALID"] = (df[c] != 0).astype("int8")

    # Cell 9: log1p + ratios + gaps (computed in float64)
    for c in LOG_TRANSFORM_COLS:
        eng[f"LOG_{c}"] = np.log1p(df[c].astype("float64"))
    eng["RETRANSMIT_IN_RATIO"] = _safe_ratio(df["RETRANSMITTED_IN_BYTES"].astype("float64"), df["IN_BYTES"].astype("float64"))
    eng["RETRANSMIT_OUT_RATIO"] = _safe_ratio(df["RETRANSMITTED_OUT_BYTES"].astype("float64"), df["OUT_BYTES"].astype("float64"))
    eng["FLOW_PKT_SIZE_GAP"] = (df["LONGEST_FLOW_PKT"] - df["SHORTEST_FLOW_PKT"]).astype("float64")
    eng["IP_PKT_LEN_GAP"] = (df["MAX_IP_PKT_LEN"] - df["MIN_IP_PKT_LEN"]).astype("float64")

    # Untouched raw columns that Notebook 1 kept as-is (e.g. TTLs, packet lengths, window sizes)
    for c in RAW_FEATURES:
        if c not in eng.columns and c not in LOG_TRANSFORM_COLS and c not in TCP_FLAG_SOURCE_COLS \
                and c not in ("PROTOCOL", "L7_PROTO", "L4_SRC_PORT", "L4_DST_PORT"):
            eng[c] = df[c]

    # Cells 6-7: one-hot PROTOCOL, top-K L7_PROTO (+ OTHER = -1), bucketed ports
    # The json from Notebook 1 stores the top-K L7 protocols rounded to ints (5.126 -> 5), but the model's
    # column names keep the exact float32 value (L7PROTO_5.125999927520752). Use the column names, so
    # every category the model knows about is matched exactly.
    l7_known = [v for v in (_suffix_value(n, "L7PROTO_") for n in art["feature_names"] if n.startswith("L7PROTO_"))
                if v is not None and v != -1]
    l7_known = np.array(l7_known or art["l7_top"], dtype="float32")
    l7_f32 = df["L7_PROTO"].astype("float32")
    l7 = l7_f32.where(l7_f32.isin(l7_known), other=-1).astype("float32")
    port_buckets = {
        "SRC_PORT": pd.cut(df["L4_SRC_PORT"], bins=art["ports"]["edges"], labels=art["ports"]["labels"],
                           right=False, include_lowest=True),
        "DST_PORT": pd.cut(df["L4_DST_PORT"], bins=art["ports"]["edges"], labels=art["ports"]["labels"],
                           right=False, include_lowest=True),
    }

    cols, unknown = {}, []
    for name in art["feature_names"]:
        if name in eng.columns:
            cols[name] = eng[name]
        elif name.startswith("PROTOCOL_") and _suffix_value(name, "PROTOCOL_") is not None:
            cols[name] = (df["PROTOCOL"] == _suffix_value(name, "PROTOCOL_")).astype("int8")
        elif name.startswith("L7PROTO_") and _suffix_value(name, "L7PROTO_") is not None:
            cols[name] = (l7 == np.float32(_suffix_value(name, "L7PROTO_"))).astype("int8")
        elif name.startswith(("SRC_PORT_", "DST_PORT_")):
            key, label = name[:8], name[9:]
            cols[name] = (port_buckets[key] == label).astype("int8")
        else:
            unknown.append(name)
    if unknown:
        raise ValueError(f"Don't know how to build these model features from raw flows: {unknown}")
    X = pd.DataFrame(cols, index=df.index)[art["feature_names"]]

    # Cell 12: scaling with the scalers fitted on the training split
    rc, sc = art["groups"]["robust_scale_cols"], art["groups"]["standard_scale_cols"]
    if rc:
        X[rc] = art["robust"].transform(X[rc])
    if sc:
        X[sc] = art["standard"].transform(X[sc])
    return X.astype("float32")
