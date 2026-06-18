"""Streamlit ML demo: load the trained Titanic model and predict survival.

Run the training script first:
    uv run python 06-scikit-learn/practicals/03_full_workflow.py

Then:
    uv run streamlit run 09-streamlit/practicals/03_ml_demo.py
"""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

MODEL_PATH = Path(__file__).resolve().parents[2] / \
    "06-scikit-learn" / "practicals" / "output" / "titanic_model.joblib"

st.set_page_config(page_title="Titanic survival", layout="centered")


@st.cache_resource
def load_model():
    if not MODEL_PATH.exists():
        st.error(f"Model not found at {MODEL_PATH}. Train it first.")
        st.stop()
    return joblib.load(MODEL_PATH)


model = load_model()
st.title("Would they have survived?")
st.caption("Demo predictor over the classic Titanic dataset.")

with st.form("passenger"):
    c1, c2 = st.columns(2)
    pclass = c1.selectbox("Passenger class", [1, 2, 3])
    sex = c2.selectbox("Sex", ["female", "male"])
    age = c1.slider("Age", 0, 90, 28)
    fare = c2.slider("Fare paid", 0.0, 500.0, 50.0)
    sibsp = c1.number_input("Siblings/spouses aboard", 0, 10, 0)
    parch = c2.number_input("Parents/children aboard", 0, 10, 0)
    embarked = st.radio("Port of embarkation", ["S", "C", "Q"], horizontal=True)
    submitted = st.form_submit_button("Predict")

if submitted:
    row = pd.DataFrame([{
        "pclass": pclass, "sex": sex, "age": age,
        "sibsp": sibsp, "parch": parch, "fare": fare, "embarked": embarked,
    }])
    prob = float(model.predict_proba(row)[0, 1])
    st.metric("P(survives)", f"{prob:.1%}")
    if prob >= 0.5:
        st.success("Model predicts: SURVIVED")
    else:
        st.warning("Model predicts: DID NOT SURVIVE")
    with st.expander("How confident is this?"):
        st.write(
            "The model is a HistGradientBoosting classifier trained on ~1000 passengers. "
            "Predictions near 0.5 are uncertain — the model has weak signal in that region."
        )
