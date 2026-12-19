"""Edge cases for detector/preprocess.py, run against the real artifacts in artifacts/."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from detector.preprocess import RAW_FEATURES, build_features, load_artifacts  # noqa: E402

ART = load_artifacts(os.path.join(ROOT, "artifacts"))
SAMPLES = pd.read_csv(os.path.join(ROOT, "data", "sample_flows.csv"))


def one(**changes):
    """Features for the first sample flow with some raw fields changed."""
    row = SAMPLES[RAW_FEATURES].iloc[[0]].copy()
    for k, v in changes.items():
        row[k] = v
    return build_features(row, ART)


def test_all_samples_give_the_training_columns_in_order():
    X = build_features(SAMPLES[RAW_FEATURES], ART)
    assert list(X.columns) == list(ART["feature_names"])
    assert X.shape == (len(SAMPLES), len(ART["feature_names"]))
    assert np.isfinite(X.to_numpy()).all()


def test_each_row_gives_the_same_result_alone_or_in_a_batch():
    batch = build_features(SAMPLES[RAW_FEATURES], ART)
    for i in (0, 7, 19):
        alone = build_features(SAMPLES[RAW_FEATURES].iloc[[i]], ART)
        np.testing.assert_allclose(alone.to_numpy()[0], batch.to_numpy()[i], rtol=1e-5, atol=1e-5)


def test_unknown_l7_protocol_goes_to_the_other_bucket():
    X = one(L7_PROTO=9999)
    l7_cols = [c for c in X.columns if c.startswith("L7PROTO_")]
    assert X["L7PROTO_-1.0"].iloc[0] == 1
    assert X[l7_cols].sum(axis=1).iloc[0] == 1


def test_known_l7_protocol_with_decimals_is_matched_exactly():
    name = "L7PROTO_5.125999927520752"
    if name not in ART["feature_names"]:
        pytest.skip("this training run has no L7 protocol 5.126 column")
    X = one(L7_PROTO=5.126)
    assert X[name].iloc[0] == 1 and X["L7PROTO_-1.0"].iloc[0] == 0


@pytest.mark.parametrize("port,bucket", [(80, "well_known"), (8080, "registered"), (50000, "ephemeral")])
def test_port_buckets(port, bucket):
    X = one(L4_DST_PORT=port)
    cols = [c for c in X.columns if c.startswith("DST_PORT_")]
    assert X[f"DST_PORT_{bucket}"].iloc[0] == 1
    assert X[cols].sum(axis=1).iloc[0] == 1


def test_negative_port_matches_no_bucket():
    X = one(L4_SRC_PORT=-7858)  # the dataset stores some ports as negative numbers
    assert X[[c for c in X.columns if c.startswith("SRC_PORT_")]].sum(axis=1).iloc[0] == 0


def test_missing_columns_are_filled_and_extra_columns_ignored():
    partial = SAMPLES[["L4_DST_PORT", "PROTOCOL", "IN_BYTES"]].head(3).assign(not_a_feature=1)
    X = build_features(partial, ART)
    assert X.shape == (3, len(ART["feature_names"])) and not X.isna().any().any()
