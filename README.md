# IoT Network Attack Detector

A small Streamlit website that classifies NetFlow records from **NF-BoT-IoT-v2** as
Benign, DDoS, DoS, Reconnaissance or Theft (or just Benign vs Attack), using the models trained in this project.

## How it fits together

```
notebooks/01..05   training pipeline (preprocess -> balance -> ML -> DL -> transformers), run on Kaggle
artifacts/         small files saved by Notebook 1 (scalers, feature list ...)
models/            trained .joblib models from Notebook 3
detector/          preprocess.py (raw flow -> model features, mirrors Notebook 1) + model.py
app.py             the website
data/sample_flows.csv   25 real flows (5 per class) for the demo
```

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app has two tabs: **Single flow** (pick a real sample, edit any field, press Detect) and
**Batch CSV** (upload raw flows, get predictions back as a downloadable CSV).

## Test

```bash
pip install -r requirements-dev.txt && pytest
```

The test checks that `detector/preprocess.py` produces the same features as the Notebook 1 code.

## Deploy (free)

Push to GitHub, then on https://share.streamlit.io choose the repo and `app.py`.

## Dataset

NF-BoT-IoT-v2 (NetFlow v2 features). The raw parquet is ~500 MB, so it is not in the repo.
`scripts/make_samples.py` rebuilds `data/sample_flows.csv` from it.
See `TEAM.md` for who did what.

## Notes

- `scikit-learn` is pinned to 1.6.1 because the models were trained and saved with that version.
- Included models: LightGBM, XGBoost, CatBoost, Decision Tree, Naive Bayes, Logistic Regression (binary + multiclass).
  Left out on purpose: Random Forest (the multiclass file is ~416 MB, over GitHub's 100 MB limit) and Linear SVM
  (it cannot output probabilities). The deep-learning and transformer `.pt` models are not loaded by this app.
- Sanity check on the 25 sample flows: LightGBM, XGBoost, CatBoost and Decision Tree classify all 25 correctly
  (the samples are only a smoke test, not a performance estimate; see the notebooks for test-set metrics).

## Project layout

- `app.py`: entry point (navigation between the pages); `styles.py`: theme and CSS; `ui.py`: shared loaders and constants
- `views/`: the three pages (`home.py`, `detector.py`, `models.py`)
- `components/`: the detector's parts (`single_flow.py`, `batch_csv.py`, `charts.py`)
- `assets/hero.html`: the animated network on the home page
- `detector/`: backend (`preprocess.py` turns raw flows into features, `model.py` loads models and predicts)
- `artifacts/` and `models/`: files produced by the notebooks; `data/`: sample flows and result summaries
- `tests/`: `pytest` tests; `scripts/smoke_test.py`: opens every page headlessly
- `.github/workflows/`: CI (tests, lint, app smoke test); `.streamlit/config.toml`: dark theme (keep this hidden folder)
- `TEAM.md`: who did what
