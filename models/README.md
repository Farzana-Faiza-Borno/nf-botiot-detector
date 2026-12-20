# Model card

The trained classifiers used by the app, with their test-set scores. They are loaded by `detector/model.py`.

## Files

Models are named `<Model>__<task>.joblib`, where task is `multiclass` (which of the 5 classes) or `binary`
(Benign vs Attack). The app finds models by looking at the files in this folder.

| Model | Files |
|-------|-------|
| LightGBM | `LightGBM__multiclass.joblib`, `LightGBM__binary.joblib` |
| XGBoost | `XGBoost__multiclass.joblib`, `XGBoost__binary.joblib` |
| CatBoost | `CatBoost__multiclass.joblib`, `CatBoost__binary.joblib` |
| Decision Tree | `Decision_Tree__multiclass.joblib`, `Decision_Tree__binary.joblib` |
| Naive Bayes | `Naive_Bayes__multiclass.joblib`, `Naive_Bayes__binary.joblib` |
| Logistic Regression | `Logistic_Regression__multiclass.joblib`, `Logistic_Regression__binary.joblib` |

`all_results.json` holds the validation and test metrics of every ML model from Notebook 3 (including the two that
are not shipped). The app shows them in the sidebar.

## Training

- Trained in Notebooks 03a and 03b on Kaggle, on the **balanced** training split from Notebook 2
  (see `docs/preprocessing.md`) with the 89 features from Notebook 1.
- Saved with **scikit-learn 1.6.1**, which is why `requirements.txt` pins that version.
  Newer versions can fail to load the Logistic Regression files.
- Inputs are the 89 scaled features in the order of `artifacts/feature_names.json`.

## Test-set results

Scores on the real, unbalanced test split (4,563,013 flows). **F1 is a macro average for the multiclass task.**

### Which attack type? (5 classes)

| Model | Accuracy | F1 | AUC | MCC |
|-------|---------:|---:|----:|----:|
| XGBoost | 0.9886 | 0.9497 | 0.9994 | 0.9800 |
| LightGBM | 0.9892 | 0.9410 | 0.9996 | 0.9812 |
| CatBoost | 0.9872 | 0.8942 | 0.9981 | 0.9776 |
| Decision Tree | 0.9952 | 0.8852 | 0.9946 | 0.9915 |
| Logistic Regression | 0.9507 | 0.7098 | n/a | 0.9163 |
| Naive Bayes | 0.9521 | 0.6601 | 0.9847 | 0.9165 |

### Benign or attack? (2 classes)

| Model | Accuracy | F1 | AUC | MCC |
|-------|---------:|---:|----:|----:|
| LightGBM | 0.9998 | 0.9999 | 1.0000 | 0.9798 |
| XGBoost | 0.9998 | 0.9999 | 1.0000 | 0.9775 |
| CatBoost | 0.9998 | 0.9999 | 1.0000 | 0.9729 |
| Decision Tree | 0.9998 | 0.9999 | 0.9994 | 0.9807 |
| Naive Bayes | 0.9483 | 0.9734 | 0.9863 | 0.2440 |
| Logistic Regression | 0.9423 | 0.9702 | 0.8834 | 0.1982 |

### How to read them

- About **99.6 % of the flows are attacks**, so in the binary task even a weak model scores 94 to 97 % on accuracy and F1.
  **MCC** is the honest number there: it is about 0.98 for the tree models and only about 0.2 for Naive Bayes and Logistic Regression.
- In the multiclass task the tree models are clearly the best. Decision Tree has high accuracy but a lower F1, which means it
  does worse on some of the smaller classes. Every class counts equally in a macro F1.
- The 25 flows in `data/sample_flows.csv` are only a smoke test: LightGBM, XGBoost, CatBoost and Decision Tree classify
  all 25 correctly.

## Other models we trained but do not ship in the app

| Model | Why it is not in `models/` |
|-------|----------------------------|
| Random Forest | The best classic model (multiclass F1 0.9654, accuracy 0.9997), but the multiclass file is about 416 MB and GitHub rejects files over 100 MB. |
| Linear SVM | It cannot output probabilities, so the app cannot show a confidence. |
| MLP, 1D-CNN, BiLSTM, TabNet | PyTorch models (`.pt`) from Notebook 4. Their scores are on the **Model results** page of the app. |
| PatchTabular, ModernTransformer, TabM | Transformer models from Notebook 5, also scored on the **Model results** page. |

## Known issues

- Logistic Regression has very large coefficients and can produce `NaN` probabilities on some flows. `detector/model.py`
  detects this and falls back to a stable softmax of the model's raw scores.
- If a model file is damaged or a library version differs, the app skips that model and shows
  "could not load" instead of crashing. Re-copy the file and run `python -m pip install -U -r requirements.txt`.
- The models were trained on one dataset and may not generalise to other networks.
