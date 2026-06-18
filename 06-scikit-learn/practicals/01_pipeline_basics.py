"""Pipeline + ColumnTransformer on the breast cancer dataset.

Run:
    uv run python 06-scikit-learn/practicals/01_pipeline_basics.py
"""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main() -> None:
    data = load_breast_cancer(as_frame=True)
    X: pd.DataFrame = data.data
    y: pd.Series = data.target          # 0 = malignant, 1 = benign

    num_cols = X.columns.tolist()       # all features are numeric here
    pre = ColumnTransformer([("num", StandardScaler(), num_cols)])

    pipe = Pipeline([
        ("pre", pre),
        ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42,
    )
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:, 1]

    print("=== test set ===")
    print(classification_report(y_test, y_pred, target_names=data.target_names))
    print("confusion matrix:\n", confusion_matrix(y_test, y_pred))
    print(f"mean predicted prob (positive class): {y_prob.mean():.3f}")


if __name__ == "__main__":
    main()
