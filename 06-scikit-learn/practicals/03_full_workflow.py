"""End-to-end workflow: EDA hints, baseline, tuned gradient boosting,
calibration, saved artifact.

Run:
    uv run python 06-scikit-learn/practicals/03_full_workflow.py
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import fetch_openml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)


def load_titanic() -> pd.DataFrame:
    df = fetch_openml("titanic", version=1, as_frame=True, parser="auto").frame
    df = df.assign(survived=lambda d: d["survived"].astype(int))
    return df


def smell(df: pd.DataFrame) -> None:
    print("shape:", df.shape)
    print("nulls per col:\n", df.isna().sum().sort_values(ascending=False).head(8))
    print("target rate:", df["survived"].mean().round(3))


def build_pipeline(model) -> Pipeline:
    num_cols = ["age", "fare", "sibsp", "parch"]
    cat_cols = ["pclass", "sex", "embarked"]
    pre = ColumnTransformer([
        ("num", Pipeline([
            ("imp", _SimpleImpute(strategy="median")),
            ("sc", StandardScaler()),
        ]), num_cols),
        ("cat", Pipeline([
            ("imp", _SimpleImpute(strategy="most_frequent")),
            ("oh", OneHotEncoder(handle_unknown="ignore")),
        ]), cat_cols),
    ])
    return Pipeline([("pre", pre), ("clf", model)])


def _SimpleImpute(strategy: str):
    from sklearn.impute import SimpleImputer
    return SimpleImputer(strategy=strategy)


def evaluate(name: str, pipe: Pipeline, X, y, cv) -> None:
    auc = cross_val_score(pipe, X, y, cv=cv, scoring="roc_auc", n_jobs=-1)
    ap = cross_val_score(pipe, X, y, cv=cv, scoring="average_precision", n_jobs=-1)
    print(f"{name:<24s} roc_auc={auc.mean():.3f}+/-{auc.std():.3f}  "
          f"ap={ap.mean():.3f}+/-{ap.std():.3f}")


def main() -> None:
    df = load_titanic()
    smell(df)

    feat_cols = ["pclass", "sex", "age", "sibsp", "parch", "fare", "embarked"]
    X, y = df[feat_cols], df["survived"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42,
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    print("\n--- CV comparison on training set ---")
    baseline = build_pipeline(LogisticRegression(max_iter=2000, class_weight="balanced"))
    boosted = build_pipeline(HistGradientBoostingClassifier(
        max_depth=4, learning_rate=0.08, max_iter=400,
    ))
    evaluate("logreg baseline", baseline, X_train, y_train, cv)
    evaluate("hist grad boosting", boosted, X_train, y_train, cv)

    print("\n--- Fitting boosted on full train, evaluating on TEST (once) ---")
    boosted.fit(X_train, y_train)
    y_pred = boosted.predict(X_test)
    y_prob = boosted.predict_proba(X_test)[:, 1]
    print(classification_report(y_test, y_pred))
    print("confusion:\n", confusion_matrix(y_test, y_pred))
    print(f"test roc_auc = {roc_auc_score(y_test, y_prob):.3f}")
    print(f"test PR-AUC  = {average_precision_score(y_test, y_prob):.3f}")

    artifact = OUT / "titanic_model.joblib"
    joblib.dump(boosted, artifact)
    print(f"\nsaved -> {artifact}")

    print("\n--- reload and predict on a new row ---")
    model = joblib.load(artifact)
    new = pd.DataFrame([{
        "pclass": 1, "sex": "female", "age": 28.0,
        "sibsp": 0, "parch": 0, "fare": 80.0, "embarked": "S",
    }])
    p = float(model.predict_proba(new)[0, 1])
    print(f"P(survives) for sample passenger = {p:.3f}")


if __name__ == "__main__":
    main()
