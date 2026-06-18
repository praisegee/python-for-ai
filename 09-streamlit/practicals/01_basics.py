"""Widgets and the rerun model.

Run:
    uv run streamlit run 09-streamlit/practicals/01_basics.py
"""

from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Streamlit basics", layout="centered")
st.title("Streamlit basics")
st.caption("Every widget interaction reruns the script top to bottom.")

# --- The rerun model ---------------------------------------------------------
st.subheader("1. Reruns")
st.write("Click the button. Notice the slider value stays — Streamlit re-reads it.")
n = st.slider("pick a number", 0, 100, 25)
if st.button("Print it"):
    st.success(f"You picked {n}")

# --- Session state -----------------------------------------------------------
st.subheader("2. Session state — survives reruns")
if "count" not in st.session_state:
    st.session_state.count = 0
col_a, col_b = st.columns(2)
if col_a.button("+1"):
    st.session_state.count += 1
if col_b.button("Reset"):
    st.session_state.count = 0
st.metric("Counter", st.session_state.count)

# --- Forms — batched submission ---------------------------------------------
st.subheader("3. Forms — no rerun until submit")
with st.form("profile"):
    name = st.text_input("Name", value="Ada")
    role = st.selectbox("Role", ["Data Analyst", "Data Scientist", "ML Engineer"])
    yrs = st.number_input("Years of experience", 0, 40, 2)
    if st.form_submit_button("Save profile"):
        st.session_state.profile = {"name": name, "role": role, "yrs": int(yrs)}

if "profile" in st.session_state:
    st.json(st.session_state.profile)
