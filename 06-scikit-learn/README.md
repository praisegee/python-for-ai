# Scikit-learn — Classical ML That Actually Pays Bills

Most ML at most companies is still tabular, classical, and built with scikit-learn. Mastering this library puts you immediately employable. Deep learning matters; it just isn't most of the problems.

## The unifying idea: the Estimator interface

Every model, transformer, and preprocessor in scikit-learn is an **estimator** — a class with the same shape:

```python
estimator.fit(X, y)        # learn from data
estimator.predict(X)       # apply to new data        (models)
estimator.transform(X)     # produce a new X          (transformers)
estimator.score(X, y)      # default metric           (models)
```

That's the entire API surface, repeated across hundreds of classes. Once you know it, the rest is hyperparameter taste.

### Why this matters

It means anything you build composes. A `StandardScaler` and a `LogisticRegression` have the same interface, so you can chain them with a `Pipeline` and the chain itself looks like an estimator. Cross-validation works on the chain. Grid search works on the chain. It's the most disciplined library in Python data science.

## The Pipeline — non-negotiable

```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression

num_cols = ["age", "income"]
cat_cols = ["country", "plan"]

pre = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
])

pipe = Pipeline([
    ("pre", pre),
    ("clf", LogisticRegression(max_iter=1000)),
])

pipe.fit(X_train, y_train)
pipe.predict(X_test)
```

**Two reasons pipelines are not optional:**

1. **They prevent data leakage.** Scaling/encoding must be `fit` on training data only. Doing it manually on the full dataset is the #1 reason real-world model performance disappoints. A pipeline inside a CV loop refits the scaler per fold automatically.
2. **They are one object you can save and ship.** `joblib.dump(pipe, "model.joblib")` — your API loads one file and calls `pipe.predict(...)`. No preprocessing code drift.

## Train / test split — and why you need three sets

```python
from sklearn.model_selection import train_test_split

X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.15, stratify=y, random_state=42)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.15, stratify=y_temp, random_state=42)
```

- **Train** — model fits.
- **Validation** — hyperparameter tuning, model selection. You touch this a lot.
- **Test** — held out until the very end. You touch this *once*, to report a number. If you tune to it, it's no longer a test set.

`stratify=y` keeps class proportions consistent — crucial for imbalanced problems.

## Cross-validation

Splitting once is noisy. Cross-validation averages over splits:

```python
from sklearn.model_selection import cross_val_score, StratifiedKFold

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1")
print(f"f1 = {scores.mean():.3f} ± {scores.std():.3f}")
```

For time series, **never use random CV** — use `TimeSeriesSplit` so you never train on the future.

## Hyperparameter tuning

```python
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV

grid = {
    "clf__C": [0.01, 0.1, 1, 10],
    "clf__penalty": ["l2"],
}
search = GridSearchCV(pipe, grid, cv=cv, scoring="f1", n_jobs=-1)
search.fit(X_train, y_train)
print(search.best_params_, search.best_score_)
```

Note `clf__C` — double underscore — accesses pipeline-step params. Use `RandomizedSearchCV` for large spaces; `GridSearchCV` for a handful of options.

For serious tuning, look at **Optuna** (Bayesian search, much smarter than grid).

## Metrics: pick before you train

You cannot reason about a classifier's "accuracy" on a 99/1 class split. Pick the metric to match the business cost.

| Problem                 | Metric                                              |
|-------------------------|------------------------------------------------------|
| Balanced classification | Accuracy                                            |
| Imbalanced classes      | F1, ROC-AUC, PR-AUC (PR-AUC for very rare positive) |
| Cost asymmetry          | Pick threshold from PR curve / business cost matrix |
| Multi-class             | Macro/Weighted F1                                   |
| Probability quality     | Brier score, log loss, calibration plot             |
| Regression              | MAE, RMSE, R², MAPE                                 |
| Ranking                 | NDCG, MAP                                            |

Print the **classification report** every time:

```python
from sklearn.metrics import classification_report, confusion_matrix
print(classification_report(y_test, y_pred))
print(confusion_matrix(y_test, y_pred))
```

## Algorithms you should know — and when to use each

| Family           | Algorithms                              | Use when                                                  |
|------------------|------------------------------------------|------------------------------------------------------------|
| Linear           | Logistic / Linear / Ridge / Lasso       | Baseline. Always start here. Interpretable.               |
| Tree             | DecisionTreeClassifier                  | Quick interpretable rules. Rarely deployed alone.         |
| Ensemble (bag)   | RandomForestClassifier                  | Strong baseline. Few hyperparams. Robust.                 |
| Ensemble (boost) | GradientBoosting / HistGradientBoosting | Highest tabular accuracy. **Default for tabular today.**  |
| Distance         | KNeighborsClassifier                    | Tiny data, low-dim, prototyping. Slow inference.          |
| Kernel           | SVC, SVR                                | High-dim, small N. RBF for nonlinear. Slow on big data.   |
| Naive            | MultinomialNB, GaussianNB               | Text baselines, very fast.                                |
| Clustering       | KMeans, DBSCAN, Agglomerative           | Unsupervised. KMeans needs k, DBSCAN needs eps.           |
| Dim. reduction   | PCA, TruncatedSVD, t-SNE, UMAP          | Visualization, decorrelation, feature compression.        |

For real tabular work in 2026, the move is: **logistic/linear baseline → HistGradientBoosting → XGBoost or LightGBM** (separate libs but with sklearn-compatible APIs). XGBoost and LightGBM often outperform sklearn's GBT on big data.

## Imbalanced data

- `class_weight="balanced"` on the model.
- `stratify=y` in train_test_split.
- Threshold tuning: model gives probabilities; the decision threshold (0.5 by default) is a business decision, not a model property.
- Don't naively use accuracy.
- Resampling (SMOTE etc.) is a last resort and easy to misuse — leakage if not inside the CV loop.

## Data leakage — the trap that costs jobs

Leakage = information from the future / from test set sneaks into training. Common forms:

- Computing means/scalers on the full dataset, then splitting. Use pipelines.
- Using a target-correlated feature that won't exist at prediction time (e.g., "received_refund" when predicting churn).
- Splitting time series randomly — your "test" rows come from before "train" rows.
- ID columns that uniquely identify a row and correlate with the target by accident.

If your CV score is suspiciously high, *assume leakage* and audit.

## Saving and loading

```python
import joblib
joblib.dump(pipe, "model.joblib")
pipe = joblib.load("model.joblib")
```

Pin your scikit-learn version. Models trained on 1.4 may not load cleanly on 1.7. `uv.lock` already pins this for you.

## Problem-solving framing for an ML task

1. **What is the unit of prediction?** A user, an order, a session? That defines the row of your training table.
2. **What is the label?** Define it precisely. "Churn" = "no activity for ≥30 days from event date."
3. **What features are available *at prediction time*?** Anything not, is leakage.
4. **What is the business cost of FP vs FN?** That picks the metric and threshold.
5. **Baseline first.** Logistic regression with 5 features. If you can't beat it by 10%, your fancy model isn't earning its complexity.
6. **Inspect errors.** Pull the worst FPs and FNs and look at them. Always reveals a feature you missed or a label quality issue.
7. **Ship a model card.** One page: what it predicts, training data window, key metrics on held-out test, known failure modes.

## Self-tests

- Build a Pipeline with ColumnTransformer that handles numeric (scale) + categorical (one-hot) columns.
- Cross-validate it with `StratifiedKFold` and report mean ± std.
- Explain why a `StandardScaler.fit()` on the full dataset before splitting is leakage.
- Tune `C` for logistic regression via `GridSearchCV` and read off `best_params_`.
- Identify the metric to use for a fraud problem (99.8% negatives).
- Save a fitted pipeline with joblib and load it in a fresh process.

## Practicals

1. `01_pipeline_basics.py` — preprocessor + classifier on the breast cancer dataset.
2. `02_cv_and_tuning.py` — CV + GridSearch, real metric reporting.
3. `03_full_workflow.py` — end-to-end: EDA hints, baseline, tuned model, save artifact.

## Resources

- Official docs: https://scikit-learn.org/stable/ — the user guide is one of the best in any library.
- "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow", 3rd ed. (Géron) — the standard text.
- "Introduction to Statistical Learning" (free PDF) — for the math behind the algorithms.
- Andrew Ng "Machine Learning Yearning" (free) — for the *process* of doing ML, not the algorithms.
