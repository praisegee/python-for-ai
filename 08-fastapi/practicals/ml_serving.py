"""Serve the Titanic scikit-learn model trained in
06-scikit-learn/practicals/03_full_workflow.py.

Run the training script first to produce the .joblib file. Then (from repo root):
    uv run uvicorn --app-dir 08-fastapi/practicals ml_serving:app --reload

Test:
    curl -X POST http://127.0.0.1:8000/predict \\
      -H "content-type: application/json" \\
      -d '{"pclass":1,"sex":"female","age":28,"sibsp":0,"parch":0,"fare":80,"embarked":"S"}'
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).resolve().parents[2] / \
    "06-scikit-learn" / "practicals" / "output" / "titanic_model.joblib"


class Passenger(BaseModel):
    pclass: Literal[1, 2, 3]
    sex: Literal["male", "female"]
    age: float = Field(ge=0, le=120)
    sibsp: int = Field(ge=0, le=20)
    parch: int = Field(ge=0, le=20)
    fare: float = Field(ge=0)
    embarked: Literal["S", "C", "Q"]


class Prediction(BaseModel):
    survived: bool
    probability: float


app = FastAPI(title="Titanic survival predictor")
_model = None


@app.on_event("startup")
def load_model() -> None:
    global _model
    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"model not found at {MODEL_PATH}. "
            "Run 06-scikit-learn/practicals/03_full_workflow.py first."
        )
    _model = joblib.load(MODEL_PATH)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model_loaded": str(_model is not None)}


@app.post("/predict", response_model=Prediction)
def predict(p: Passenger) -> Prediction:
    if _model is None:
        raise HTTPException(503, "model not loaded")
    row = pd.DataFrame([p.model_dump()])
    prob = float(_model.predict_proba(row)[0, 1])
    return Prediction(survived=prob >= 0.5, probability=prob)
