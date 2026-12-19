# Team contributions

| Member | Name | GitHub | Role |
|--------|------|--------|------|
| A | _Name 1_ | @username | Home page and detector page frame, balancing / ML part 1 / transformers notebooks, CI smoke test, deployment |
| B | _Name 2_ | @username | Preprocessing, single-flow tab, preprocessing tests, tests workflow |
| C | _Name 3_ | @username | Model integration, CSV tab, model results page, model tests, lint workflow |

| | **A** (_Name 1_, @username) | **B** (_Name 2_, @username) | **C** (_Name 3_, @username) |
|---|---|---|---|
| **Notebooks** | `02_data_balancing`, `03a_ml_models_part1`, `05_transformer_models` | `01_preprocessing` | `03b_ml_models_part2`, `04_dl_models` |
| **App code** | `app.py`, `views/home.py`, `assets/hero.html`, `views/detector.py` (page frame, sidebar, tabs) | `components/single_flow.py` (Check one flow), `components/charts.py`, `styles.py` | `components/batch_csv.py` (Check many flows), `views/models.py` (Model results), `ui.py` |
| **Backend** | | `detector/preprocess.py`, `artifacts/`, `data/`, `scripts/make_samples.py` | `detector/model.py`, `models/`, `data/results/` |
| **pytest** | | `tests/test_preprocess.py`, `tests/test_preprocess_edge.py`, `tests/reference_nb1.py` | `tests/test_model.py` |
| **GitHub Actions** | `.github/workflows/app-smoke.yml`, `scripts/smoke_test.py` | `.github/workflows/tests.yml` | `.github/workflows/lint.yml`, `ruff.toml` |
| **Deployment** | Streamlit Community Cloud, live link in README | | |
| **Docs and report** | repo skeleton, report: balancing and transformers | `docs/preprocessing.md` | `README.md`, `models/README.md` (model card) |

## Order of pushing

1. **A** creates the GitHub repo and pushes the skeleton to `main`: `.gitignore`, `README.md`, `requirements.txt`,
   `requirements-dev.txt`, `TEAM.md`.
2. **B** pushes branch `b/preprocessing`, opens a pull request, **C** reviews and merges it.
3. **C** pushes branch `c/models-and-results`, **A** reviews and merges it.
4. **A** pushes branch `a/home-detector-deploy`, **B** reviews and merges it. Then A deploys.

## How everyone's work shows up on GitHub

- Commit **from your own GitHub account** (`git config user.name` and `user.email` must match your account).
- Work on your own branch, commit in small steps, open a Pull Request and let a teammate review it.
- Merge with **Create a merge commit** (not squash) so every commit keeps its author.
- Only add the files in your own column. Don't re-upload everything from one laptop.
- The web app code was written with AI assistance; each member should be able to explain their own files.
