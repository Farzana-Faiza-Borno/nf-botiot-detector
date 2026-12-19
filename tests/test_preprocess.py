import json
import os
import sys

import joblib
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

from detector.preprocess import RAW_FEATURES, build_features, load_artifacts, missing_artifacts  # noqa: E402
from reference_nb1 import nb1_fit_scale, nb1_unscaled  # noqa: E402


def make_artifacts(raw, out_dir):
    X, top_l7 = nb1_unscaled(raw)
    Xs, rs, ss, groups = nb1_fit_scale(X)
    os.makedirs(out_dir, exist_ok=True)
    json.dump(list(Xs.columns), open(f"{out_dir}/feature_names.json", "w"))
    json.dump(groups, open(f"{out_dir}/scaler_column_groups.json", "w"))
    json.dump({"top_k": 15, "categories": [int(v) for v in top_l7]}, open(f"{out_dir}/l7_proto_top_k_categories.json", "w"))
    json.dump({"edges": [0, 1024, 49152, 65536], "labels": ["well_known", "registered", "ephemeral"]},
              open(f"{out_dir}/port_bucket_scheme.json", "w"))
    json.dump(sorted(raw["Attack"].unique()), open(f"{out_dir}/attack_classes.json", "w"))
    joblib.dump(rs, f"{out_dir}/robust_scaler.joblib")
    joblib.dump(ss, f"{out_dir}/standard_scaler.joblib")
    return Xs


def test_matches_notebook_1(tmp_path):
    raw = pd.read_csv(os.path.join(ROOT, "data", "sample_flows.csv"))
    expected = make_artifacts(raw, str(tmp_path))
    assert not missing_artifacts(str(tmp_path))
    got = build_features(raw[RAW_FEATURES], load_artifacts(str(tmp_path)))
    assert list(got.columns) == list(expected.columns)
    np.testing.assert_allclose(got.to_numpy(), expected.to_numpy(), rtol=1e-4, atol=1e-4)


def test_missing_raw_columns_default_to_zero(tmp_path):
    raw = pd.read_csv(os.path.join(ROOT, "data", "sample_flows.csv"))
    make_artifacts(raw, str(tmp_path))
    got = build_features(raw[["L4_DST_PORT", "PROTOCOL", "IN_BYTES"]].head(2), load_artifacts(str(tmp_path)))
    assert got.shape[0] == 2 and not got.isna().any().any()
