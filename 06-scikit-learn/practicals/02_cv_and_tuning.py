"""Cross-validation + GridSearchCV done correctly.

Run:
    uv run python 06-scikit-learn/practicals/02_cv_and_tuning.py
"""

from __future__ import annotations

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main() -> None:
    data = load_breast_cancer(as_frame=True)
    X, y = data.data, data.target

    pipe = Pipeline([
        ("pre", ColumnTransformer([("num", StandardScaler(), X.columns.tolist())])),
        ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
    ])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    print("--- baseline 5-fold CV ---")
    f1 = cross_val_score(pipe, X, y, cv=cv, scoring="f1")
    auc = cross_val_score(pipe, X, y, cv=cv, scoring="roc_auc")
    print(f"f1     : {f1.mean():.4f} +/- {f1.std():.4f}")
    print(f"roc_auc: {auc.mean():.4f} +/- {auc.std():.4f}")

    print("\n--- GridSearchCV over C ---")
    grid = {"clf__C": np.logspace(-3, 2, 8)}
    search = GridSearchCV(pipe, grid, cv=cv, scoring="f1", n_jobs=-1, refit=True)
    search.fit(X, y)
    print("best params:", search.best_params_)
    print(f"best CV f1 : {search.best_score_:.4f}")


if __name__ == "__main__":
    main()
