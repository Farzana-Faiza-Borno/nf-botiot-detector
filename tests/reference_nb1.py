"""Notebook 1 cells 5-9 and 12 copied almost verbatim, used only to check detector/preprocess.py."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler, StandardScaler

TOP_K_L7 = 15


def nb1_unscaled(df, top_l7_values=None):
    df = df.copy()
    for src_col, prefix in {"TCP_FLAGS": "FLOW", "CLIENT_TCP_FLAGS": "CLIENT", "SERVER_TCP_FLAGS": "SERVER"}.items():
        vals = df[src_col].astype("int32")
        for flag_name, bit in [("FIN", 1), ("SYN", 2), ("RST", 4), ("PSH", 8), ("ACK", 16), ("URG", 32)]:
            df[f"{prefix}_{flag_name}"] = ((vals & bit) > 0).astype("int8")
        df = df.drop(columns=[src_col])

    df = pd.concat([df.drop(columns=["PROTOCOL"]), pd.get_dummies(df["PROTOCOL"], prefix="PROTOCOL").astype("int8")], axis=1)

    if top_l7_values is None:
        top_l7_values = df["L7_PROTO"].value_counts().head(TOP_K_L7).index.tolist()
    b = df["L7_PROTO"].where(df["L7_PROTO"].isin(top_l7_values), other=-1)
    df = pd.concat([df.drop(columns=["L7_PROTO"]), pd.get_dummies(b, prefix="L7PROTO").astype("int8")], axis=1)

    edges, labels = [0, 1024, 49152, 65536], ["well_known", "registered", "ephemeral"]
    for col, prefix in [("L4_SRC_PORT", "SRC_PORT"), ("L4_DST_PORT", "DST_PORT")]:
        bucketed = pd.cut(df[col], bins=edges, labels=labels, right=False, include_lowest=True)
        df = pd.concat([df.drop(columns=[col]), pd.get_dummies(bucketed, prefix=prefix).astype("int8")], axis=1)

    for col in ["ICMP_TYPE", "ICMP_IPV4_TYPE", "DNS_QUERY_ID", "DNS_QUERY_TYPE", "DNS_TTL_ANSWER", "FTP_COMMAND_RET_CODE"]:
        df[f"{col}_VALID"] = (df[col] != 0).astype("int8")

    log_cols = ["IN_BYTES", "OUT_BYTES", "IN_PKTS", "OUT_PKTS", "FLOW_DURATION_MILLISECONDS", "DURATION_IN",
                "DURATION_OUT", "SRC_TO_DST_SECOND_BYTES", "DST_TO_SRC_SECOND_BYTES", "SRC_TO_DST_AVG_THROUGHPUT",
                "DST_TO_SRC_AVG_THROUGHPUT", "RETRANSMITTED_IN_BYTES", "RETRANSMITTED_IN_PKTS",
                "RETRANSMITTED_OUT_BYTES", "RETRANSMITTED_OUT_PKTS"]
    for c in log_cols:
        df[f"LOG_{c}"] = np.log1p(df[c].astype("float64")).astype("float32")

    def safe_ratio(n, d):
        return (n / d.replace(0, np.nan)).fillna(0).astype("float32")

    df["RETRANSMIT_IN_RATIO"] = safe_ratio(df["RETRANSMITTED_IN_BYTES"], df["IN_BYTES"])
    df["RETRANSMIT_OUT_RATIO"] = safe_ratio(df["RETRANSMITTED_OUT_BYTES"], df["OUT_BYTES"])
    df["FLOW_PKT_SIZE_GAP"] = (df["LONGEST_FLOW_PKT"] - df["SHORTEST_FLOW_PKT"]).astype("float32")
    df["IP_PKT_LEN_GAP"] = (df["MAX_IP_PKT_LEN"] - df["MIN_IP_PKT_LEN"]).astype("float32")
    df = df.drop(columns=log_cols)
    return df.drop(columns=[c for c in ["Label", "Attack"] if c in df.columns]), top_l7_values


def nb1_fit_scale(X):
    robust_cols = [c for c in ["MIN_TTL", "MAX_TTL", "LONGEST_FLOW_PKT", "SHORTEST_FLOW_PKT", "MIN_IP_PKT_LEN",
                               "MAX_IP_PKT_LEN", "TCP_WIN_MAX_IN", "TCP_WIN_MAX_OUT", "FLOW_PKT_SIZE_GAP",
                               "IP_PKT_LEN_GAP", "NUM_PKTS_UP_TO_128_BYTES", "NUM_PKTS_128_TO_256_BYTES",
                               "NUM_PKTS_256_TO_512_BYTES", "NUM_PKTS_512_TO_1024_BYTES",
                               "NUM_PKTS_1024_TO_1514_BYTES"] if c in X.columns]
    std_cols = [c for c in X.columns if c.startswith("LOG_") or c in ("RETRANSMIT_IN_RATIO", "RETRANSMIT_OUT_RATIO")]
    rs, ss = RobustScaler().fit(X[robust_cols]), StandardScaler().fit(X[std_cols])
    X = X.copy()
    X[robust_cols] = rs.transform(X[robust_cols])
    X[std_cols] = ss.transform(X[std_cols])
    groups = {"robust_scale_cols": robust_cols, "standard_scale_cols": std_cols,
              "untouched_cols": [c for c in X.columns if c not in robust_cols + std_cols]}
    return X.astype("float32"), rs, ss, groups
