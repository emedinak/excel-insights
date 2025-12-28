import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

import streamlit as st
import pandas as pd
from src.schema import auto_map_columns, REQUIRED_FIELDS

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

    st.success("Minimum schema satisfied ✅ Next: cleaning + metrics.")

