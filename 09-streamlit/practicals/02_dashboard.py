"""Dashboard: sidebar filters + cached data + responsive charts.

Run:
    uv run streamlit run 09-streamlit/practicals/02_dashboard.py
"""

from __future__ import annotations

import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Tips dashboard", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = sns.load_dataset("tips")
    return df.assign(tip_pct=lambda d: d["tip"] / d["total_bill"] * 100)


df = load_data()

# --- Sidebar filters ---------------------------------------------------------
with st.sidebar:
    st.title("Filters")
    days = st.multiselect("Day", sorted(df["day"].unique()), default=list(df["day"].unique()))
    times = st.multiselect("Shift", ["Lunch", "Dinner"], default=["Lunch", "Dinner"])
    smoker = st.radio("Smoker", ["All", "Yes", "No"], horizontal=True)
    bill_range = st.slider(
        "Total bill range ($)",
        float(df["total_bill"].min()), float(df["total_bill"].max()),
        (float(df["total_bill"].min()), float(df["total_bill"].max())),
    )

mask = df["day"].isin(days) & df["time"].isin(times) & df["total_bill"].between(*bill_range)
if smoker != "All":
    mask &= df["smoker"] == smoker
view = df[mask]

# --- Top metrics -------------------------------------------------------------
st.title("Tipping behaviour — interactive view")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Tickets", f"{len(view):,}")
c2.metric("Avg bill", f"${view['total_bill'].mean():.2f}")
c3.metric("Avg tip", f"${view['tip'].mean():.2f}")
c4.metric("Avg tip %", f"{view['tip_pct'].mean():.1f}%")

# --- Charts ------------------------------------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Bill vs tip")
    st.scatter_chart(view, x="total_bill", y="tip", color="sex")
with right:
    st.subheader("Tip % distribution")
    st.bar_chart(view["tip_pct"].round(0).value_counts().sort_index())

# --- Raw data (hidden by default) -------------------------------------------
with st.expander("Inspect filtered rows"):
    st.dataframe(view, use_container_width=True)
