# models/

Already filled in. To refresh them, re-run Notebook 3 and copy the new files here.

Trained models (copied) from the Notebook 3 output (`nb3_ml_models/models/`) here. Names must stay as the notebooks saved them:

```
LightGBM__multiclass.joblib     LightGBM__binary.joblib
XGBoost__multiclass.joblib      XGBoost__binary.joblib
Decision_Tree__multiclass.joblib ...
```

Optional: also copy `nb3_ml_models/results/all_results.json` here to show test metrics in the sidebar.

GitHub rejects files over 100 MB. Random Forest models are usually far bigger, so keep those out of the repo
(or use Git LFS). LightGBM / XGBoost / Decision Tree are small enough.
The PyTorch / TabNet / transformer models (`.pt`) are not loaded by this simple app.
