import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

import streamlit as st
import pandas as pd

from src.schema import auto_map_columns, REQUIRED_FIELDS
from src.ingest import standardize_sales_df
from src import metrics

st.set_page_config(page_title="Excel Insights", layout="wide")
st.title("Upload your Excel — I explain it")

uploaded = st.file_uploader("Upload Excel (.xlsx)", type=["xlsx"])

if uploaded:
    raw = pd.read_excel(uploaded)

    st.subheader("Raw preview")
    st.dataframe(raw.head(10), use_container_width=True)

    mapping = auto_map_columns(raw.columns)

    st.subheader("Detected column mapping")
    st.json(mapping)

    missing = [f for f in REQUIRED_FIELDS if f not in mapping]
    if missing:
        st.error(f"Missing required fields: {missing}")
        st.write("Fix: rename columns OR we add a manual mapping UI next.")
        st.stop()

    df = standardize_sales_df(raw, mapping)

    st.subheader("Canonical (cleaned) preview")
    st.dataframe(df.head(10), use_container_width=True)

    st.markdown("---")
    st.header("Answers")

    # 1) Product that makes most money
    res = metrics.product_most_money(df)
    st.subheader("Which product makes me the most money?")
    st.write(f"Ranking by **{res['metric']}**")
    st.dataframe(res["top"].reset_index(), use_container_width=True)

    # 2) Month sold least
    st.subheader("Which month did I sell the least?")
    st.dataframe(metrics.month_sold_least(df).reset_index(name="net_revenue"), use_container_width=True)

    # 3) Best seller
    st.subheader("Who is my best seller?")
    bs = metrics.best_seller(df)
    if bs.empty:
        st.info("No seller column detected in this file.")
    else:
        st.dataframe(bs.reset_index(name="net_revenue"), use_container_width=True)

    # 4) Online vs store (channels)
    st.subheader("How much do I sell online vs store?")
    ch = metrics.online_vs_store(df)
    if ch.empty:
        st.info("No channel column detected in this file.")
    else:
        st.dataframe(ch.reset_index(name="net_revenue"), use_container_width=True)

    # 5) Discounts hurting revenue?
    st.subheader("Are discounts hurting my revenue?")
    st.json(metrics.discounts_hurting(df))
