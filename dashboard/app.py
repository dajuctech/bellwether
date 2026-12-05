"""A simple web UI (Streamlit) to explore the data the pipeline downloaded.

Run it with:
    uv sync --extra dashboard
    uv run streamlit run dashboard/app.py

This is the "Data Explorer" view. As you implement the model and simulation steps,
you can add a "Today's trades" and a "Capital over time" view here too.
"""
from __future__ import annotations
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "local_data"

st.set_page_config(page_title="Bellwether — Data Explorer", page_icon="📈", layout="wide")
st.title("📈 Bellwether — Data Explorer")
st.caption("Explore the prices and economy data the pipeline downloaded. "
           "Model and trading views appear here as you build Steps 2–4.")

prices_path = DATA / "prices.parquet"
if not prices_path.exists():
    st.warning("No data yet. Run `uv run python main.py` first to download the data, then refresh this page.")
    st.stop()

# ---- load the downloaded prices ----
prices = pd.read_parquet(prices_path)
prices["Date"] = pd.to_datetime(prices["Date"])

# ---- top summary ----
c1, c2, c3 = st.columns(3)
c1.metric("Companies", prices["Ticker"].nunique())
c2.metric("Price rows", f"{len(prices):,}")
c3.metric("Date range", f"{prices['Date'].min().date()} → {prices['Date'].max().date()}")

# ---- sidebar controls ----
st.sidebar.header("Controls")
tickers = sorted(prices["Ticker"].unique())
ticker = st.sidebar.selectbox("Pick a company", tickers)
years = st.sidebar.slider("Years to show", 1, 25, 5)

# ---- price chart for the chosen company ----
one = prices[prices["Ticker"] == ticker].sort_values("Date")
cutoff = one["Date"].max() - pd.DateOffset(years=years)
one = one[one["Date"] >= cutoff]

st.subheader(f"{ticker} — daily close price (last {years} years)")
st.plotly_chart(px.line(one, x="Date", y="Close"), width="stretch")

with st.expander("Latest 10 rows of raw data"):
    st.dataframe(one[["Date", "Open", "High", "Low", "Close", "Volume"]].tail(10), width="stretch")

# ---- macro (FRED) series ----
st.subheader("Economy data (FRED)")
macro_files = sorted(DATA.glob("fred_*.parquet"))
if not macro_files:
    st.info("No macro files found yet.")
else:
    names = [f.stem.replace("fred_", "") for f in macro_files]
    pretty = {"FEDFUNDS": "Fed interest rate", "CPILFESL": "Core inflation (CPI)",
              "GDPPOT": "Potential GDP", "DGS1": "1-yr Treasury yield",
              "DGS5": "5-yr Treasury yield", "DGS10": "10-yr Treasury yield"}
    choice = st.selectbox("Pick a series", names, format_func=lambda n: f"{n} — {pretty.get(n, n)}")
    m = pd.read_parquet(DATA / f"fred_{choice}.parquet").reset_index()
    date_col, value_col = m.columns[0], m.columns[1]
    st.plotly_chart(px.line(m, x=date_col, y=value_col, title=pretty.get(choice, choice)),
                    width="stretch")
