# IoT Network Attack Detector

A Streamlit web app that reads **NetFlow records** from smart-device (IoT) networks and tells you whether each flow is
**Benign**, **DDoS**, **DoS**, **Reconnaissance** or **Theft** (or just Benign vs Attack), using machine-learning models
trained on the **NF-BoT-IoT-v2** dataset.

**Live demo:** https://nf-botiot-detector-awobqgtarxmwkkxjdxalwe.streamlit.app/

> The first load can take a moment because free Streamlit apps go to sleep when nobody uses them.

## What the app does

| Page | What you can do |
|------|-----------------|
| **Home** | A live animation of an IoT network under attack, the headline results, the five traffic classes and how the pipeline works. |
| **Detector** | **Check one flow:** pick a real example (or edit any value), press *Analyse flow* and get the class, the confidence, a probability chart and what the other models say.<br>**Check many flows (CSV):** upload a CSV of flows and get a prediction per row, a summary, a class chart and a download. If your file has the true labels it also shows how many the model got right. |
| **Model results** | Test-set scores of all 15 models we trained (classic ML, deep learning, transformers), with a chart, a table and a download. |

## Results at a glance

Scores on the held-out test set (4.56 million flows, never used for training). Details are in [`models/README.md`](models/README.md).

| Task | Best model in the app | Accuracy | F1 | MCC |
|------|-----------------------|---------:|---:|----:|
| Which attack type? (5 classes) | XGBoost | 0.9886 | 0.9497 | 0.9800 |
| Benign or attack? (2 classes) | LightGBM (XGBoost, CatBoost and Decision Tree score the same) | 0.9998 | 0.9999 | 0.9798 |

The best model overall is Random Forest (multiclass F1 0.9654), but it is not in the app: its multiclass file is about
416 MB, over GitHub's 100 MB limit. Multiclass F1 is a macro average, so the very rare *Theft* class weighs as much
as the big classes. That is why F1 is lower than accuracy.

## How it fits together

```
notebooks/            the training pipeline, run on Kaggle (see "Training pipeline" below)
artifacts/            small files saved by Notebook 1: scalers, feature list, port buckets, class names
models/               trained .joblib models from Notebook 3, plus all_results.json
detector/             backend: preprocess.py (raw flow -> 89 model features) and model.py (load + predict)
app.py                entry point of the website (navigation between the pages)
views/                the three pages: home.py, detector.py, models.py
components/           the detector's parts: single_flow.py, batch_csv.py, charts.py
styles.py, ui.py      theme and CSS, shared loaders and constants
assets/hero.html      the animated network on the home page
data/                 sample_flows.csv (25 real flows, 5 per class) and the deep-learning / transformer result summaries
tests/                pytest tests
scripts/              make_samples.py (rebuilds the sample flows) and smoke_test.py (opens every page headlessly)
docs/preprocessing.md how a raw flow becomes model features
.github/workflows/    CI: tests, lint and an app smoke test
```

## Run it locally

Python 3.12 is recommended.

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1        Mac/Linux:  source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

`scikit-learn` is pinned to **1.6.1** because the models were saved with that version. On Windows, use `python -m ...`
as above if `pip.exe` or `streamlit.exe` are blocked.

## Tests and CI

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q          # 39 tests
python scripts/smoke_test.py # opens every page of the app and fails on any error
```

- `tests/test_preprocess.py` and `tests/test_preprocess_edge.py` check that `detector/preprocess.py` gives the same
  features as the Notebook 1 code, and cover edge cases (unknown protocols, negative ports, missing columns).
- `tests/test_model.py` checks that every shipped model loads, returns valid probabilities and is accurate on the sample flows.
- GitHub Actions runs the tests, a lint check (ruff) and the app smoke test on every push and pull request.

## Training pipeline

| Notebook | What it does |
|----------|--------------|
| `01_preprocessing` | Cleans the 30.4 M raw flows, engineers 89 features, makes a stratified 70/15/15 split and saves the scalers. |
| `02_data_balancing` | Rebalances the training split only (synthetic Benign and Theft rows, reduced DDoS and DoS). |
| `03a`, `03b` ML models | Naive Bayes, Logistic Regression, Linear SVM, Decision Tree, Random Forest, XGBoost, LightGBM, CatBoost. |
| `04_dl_models` | MLP, 1D-CNN, BiLSTM and TabNet. |
| `05_transformer_models` | PatchTabular, ModernTransformer and TabM. |

The raw dataset (about 500 MB as parquet) is not in the repo. `scripts/make_samples.py` rebuilds `data/sample_flows.csv` from it.

## Deployment

The app is deployed free on [Streamlit Community Cloud](https://share.streamlit.io): repository `main` branch,
main file `app.py`, Python 3.12.

## Limitations

- Trained and tested on **one dataset** (NF-BoT-IoT-v2). It may not transfer to other networks.
- The *Benign* and *Theft* classes are rare in the real data, so the training set contains **synthetic** rows for them
  (see `docs/preprocessing.md`). Scores on those classes deserve extra care.
- The 25 sample flows are a smoke test, not a performance estimate. Use the test-set numbers for that.
- Random Forest and Linear SVM are scored in the notebooks but not offered in the app, and the deep-learning and
  transformer (`.pt`) models are not loaded by it.
- This is a university course project and a demo, **not a production security tool**.

## Team

See [`TEAM.md`](TEAM.md) for who did what.

## Dataset

NF-BoT-IoT-v2, from the University of Queensland NetFlow dataset collection (Sarhan, Layeghy and Portmann).
It contains NetFlow v2 records of benign and attack traffic from an IoT network.
