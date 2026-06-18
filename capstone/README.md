# Capstone — One End-to-End Project

This is the project you put on your CV. The frameworks aren't the point; the *narrative* is. A potential employer should be able to look at this repo and see: business question → data → analysis → model → API → UI → story.

## The brief

Pick **one** real-ish problem. Suggested defaults (in order of "least likely to be cliché"):

1. **Energy demand forecasting** — public data from your local utility or ENTSO-E. Predict next-day demand. Useful for ops; novel-feeling on a CV.
2. **Customer churn prediction** — IBM Telco Churn dataset (Kaggle). Classical, well-understood, lets you focus on the storytelling.
3. **Loan default risk** — LendingClub or Home Credit (Kaggle). Tabular, real business framing.
4. **Air quality forecasting** — OpenAQ data for your city. Easy to explain to non-technical people.
5. **Sales forecasting for a small business** — synthesize or use Walmart M5. Time-series + segmentation.

Whatever you pick, the success criterion is the same: a non-technical person can read your one-page case study and act on it.

## Deliverables

A 6-piece portfolio artifact:

```
churn-capstone/
  README.md                  # case study (the most important file)
  data/
    raw/                     # immutable inputs
    interim/                 # intermediate parquet
    processed/               # model-ready
  notebooks/
    01_eda.ipynb             # the exploration
    02_modeling.ipynb        # the experiments
  src/                       # production code (not notebooks)
    data.py                  # load + clean
    features.py              # transforms
    train.py                 # CLI to train and save model.joblib
    predict.py               # CLI for batch scoring
    api.py                   # FastAPI app
  app/
    dashboard.py             # Streamlit app
  models/
    model.joblib
    model_card.md
  tests/
    test_features.py
  pyproject.toml
  uv.lock
  Dockerfile
  Makefile                   # 'make train', 'make api', 'make demo'
```

This shape signals "this candidate has shipped something" louder than any line on a CV.

## The pipeline

1. **Define success.** Write the prediction unit, the label, the evaluation metric, and the acceptance threshold *before* you touch the data. One paragraph in the README. You will revise it. That's fine.
2. **EDA notebook.** Smell test, missing-data analysis, target distribution, top-line correlations, baseline questions answered with charts. The output is a single sentence per question.
3. **Feature engineering.** Move from notebook to `src/features.py` once a transform survives one iteration. Notebooks are scratch; `src/` is the contract.
4. **Modeling notebook.** Baseline (logistic), then HGBT, then optional tuning. CV reports with mean ± std. Pick the simplest model that beats baseline by your threshold.
5. **`train.py` CLI.** Reads parameters from CLI/YAML, fits the pipeline, saves `model.joblib` + a metrics JSON.
6. **`api.py` FastAPI.** Loads the model on startup. One `/predict` endpoint with Pydantic-validated input. `/health` for monitoring.
7. **`dashboard.py` Streamlit.** Sidebar of input controls; main area shows the prediction and a single explanatory chart (e.g., SHAP-style feature contributions, or "where this passenger sits in the population").
8. **README case study** — the doc described below.
9. **Model card** — one page in `models/model_card.md`. Inputs, training window, expected accuracy ranges, known failure modes, last refresh date.
10. **Tests.** A handful of unit tests for `features.py`. You don't need 100% coverage; you need to prove you write tests at all.

## The case-study README

Hiring managers skim this. Structure (steal it):

```
# Predicting Customer Churn for a Telco

## Problem
One sentence: who, what, why. "Telco loses ~25% of customers annually. Identifying
likely churners 30 days early gives retention teams time to intervene."

## Data
Where it came from, what each row is, how many, time window, license. One chart:
target rate by segment.

## Approach
- Baseline: logistic regression with 7 features → AUC 0.72.
- Final:  HistGradientBoosting with engineered features → AUC 0.86 on held-out test.
- Why this model: simpler than deep learning, beats baseline by 14 points, ships in
  under 10MB.

## Results
- 0.86 AUC, 0.41 PR-AUC on a 12,000-row held-out set.
- At a precision of 0.6, we capture 47% of true churners.
- A retention budget of $50/customer pays for itself if save rate > X%.

## What I'd do with more time
- Feature: usage trend in last 30 days.
- Calibration: probabilities are slightly overconfident (Brier=0.18).
- Time-based CV instead of random — captures concept drift.

## How to run
- `make train` — trains and writes models/model.joblib
- `make api`   — serves at :8000
- `make demo`  — opens Streamlit at :8501

## Demo
Loom: <2-minute video walking through the dashboard>
```

The "What I'd do with more time" section is underrated. It signals you know the limits of your work.

## How to present it in interviews

- **Start with the business outcome**, not the model. "I built a churn predictor that captures 47% of leaving customers..."
- **Walk through one decision**, in depth. Why HGBT over logistic? Why 0.6 precision? Interviewers can tell when you're parroting and when you've actually made trade-offs.
- **Have one chart memorized.** Show it on the call. It anchors the conversation.
- **Acknowledge what's missing.** Saying "I didn't have time to do calibration; here's how I would" is more credible than pretending the work is complete.

## Time estimate

If you do nothing else and study daily: **3–4 weeks** end-to-end for someone who has finished the modules. Most of the time is EDA and the README, not the model.

## Anti-patterns to avoid

- **Three half-built notebooks instead of one finished pipeline.** A finished thing beats three impressive-sounding things.
- **An accuracy of 99%.** Almost always a leakage bug.
- **A README that lists frameworks used.** Nobody cares. Lead with the problem and the result.
- **A Streamlit app with 12 controls.** One question per app.
- **A model with no `model_card.md`.** It signals you don't ship.
