# artifacts/

Already filled in from the Notebook 1 run. To refresh them, re-run Notebook 1 and copy the 7 files again.

Copy these 7 small files from the **Notebook 1 output** (`nb1_source_preprocessed/` on Kaggle) into this folder:

```
feature_names.json
scaler_column_groups.json
robust_scaler.joblib
standard_scaler.joblib
l7_proto_top_k_categories.json
port_bucket_scheme.json
attack_classes.json
```

The app uses them to transform a raw flow exactly the way the training data was transformed.
