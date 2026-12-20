# artifacts/

Small files saved by `notebooks/01_preprocessing.ipynb`. The app uses them to transform a raw flow **exactly** the
way the training data was transformed (see `docs/preprocessing.md`).

| File | What it holds | Used for |
|------|---------------|----------|
| `feature_names.json` | The 89 model features, in the order the models expect | building and ordering the feature columns |
| `scaler_column_groups.json` | Which columns are robust-scaled (15), standard-scaled (17) or left alone (57) | scaling |
| `robust_scaler.joblib` | `RobustScaler` fitted on the training split | scaling TTLs, packet lengths, window sizes, size histograms |
| `standard_scaler.joblib` | `StandardScaler` fitted on the training split | scaling the log-transformed columns and ratios |
| `l7_proto_top_k_categories.json` | The 15 most frequent `L7_PROTO` values (stored rounded to whole numbers) | application-protocol one-hot columns |
| `port_bucket_scheme.json` | Port bucket edges `[0, 1024, 49152, 65536]` and labels `well_known`, `registered`, `ephemeral` | source and destination port buckets |
| `attack_classes.json` | The class names: Benign, DDoS, DoS, Reconnaissance, Theft | turning model output numbers into names |

Notes:

- All 7 files are needed. The app shows a "missing files" message if one is absent.
- `L7_PROTO` is matched using the exact column names in `feature_names.json` (for example `L7PROTO_5.125999927520752`),
  because the json stores the categories rounded.
- To refresh them, re-run Notebook 1 and copy the 7 files from its `nb1_source_preprocessed/` output.
  The models in `models/` were trained with these exact artifacts, so replace both together.
