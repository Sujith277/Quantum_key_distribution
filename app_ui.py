# app_ui.py
import os
from pathlib import Path

import streamlit as st
import pandas as pd

from pseudonymizer import pseudonymize_csv
from reverse_pseudonymizer import recover_csv
from differential_privacy import apply_dp_to_csv
from ml_risk_model import run_risk_model


st.set_page_config(
    page_title="Quantum-Secure Data Protection System",
    page_icon="🔒",
    layout="wide",
)

st.title("🔐 Quantum-Secure Data Protection System")

st.markdown(
    """
This UI lets you **upload CSV files** and run different privacy-preserving operations:

1. **Pseudonymize Data** (QKD-secured tokens)  
2. **Recover Original Data** (for authorized access)  
3. **Apply Differential Privacy** to numeric columns  
4. **Run ML Re-Identification Risk Analysis**  
"""
)

st.divider()

# ---------- CORE OPERATIONS ----------
st.header("1️⃣ Core Operations")

uploaded_file = st.file_uploader(
    "Upload CSV File (used for pseudonymization / recovery / DP)",
    type=["csv"],
)

col1, col2, col3 = st.columns(3)

if col1.button("🔐 Pseudonymize Data"):
    if uploaded_file is None:
        st.error("Please upload an ORIGINAL CSV file first.")
    else:
        input_path = "ui_input_original.csv"
        output_path = "pseudonymized_data.csv"

        with open(input_path, "wb") as f:
            f.write(uploaded_file.read())

        pseudonymize_csv(input_path, output_path)

        st.success("Data pseudonymized successfully!")
        df = pd.read_csv(output_path)
        st.subheader("Preview — Pseudonymized Data")
        st.dataframe(df.head())

        with open(output_path, "rb") as f:
            st.download_button(
                "⬇ Download Pseudonymized CSV",
                data=f,
                file_name="pseudonymized_data.csv",
                mime="text/csv",
            )

if col2.button("🔓 Recover Original Data"):
    if uploaded_file is None:
        st.error("Upload a PSEUDONYMIZED CSV to recover.")
    else:
        input_path = "ui_input_pseudo.csv"
        output_path = "recovered_data.csv"

        with open(input_path, "wb") as f:
            f.write(uploaded_file.read())

        recover_csv(input_path, output_path)

        st.success("Original data recovered (for authorized use)!")
        df = pd.read_csv(output_path)
        st.subheader("Preview — Recovered Data")
        st.dataframe(df.head())

        with open(output_path, "rb") as f:
            st.download_button(
                "⬇ Download Recovered CSV",
                data=f,
                file_name="recovered_data.csv",
                mime="text/csv",
            )

if col3.button("🛡 Apply Differential Privacy"):
    if uploaded_file is None:
        st.error("Upload a PSEUDONYMIZED CSV for DP protection.")
    else:
        input_path = "ui_input_dp.csv"
        output_path = "dp_protected_data.csv"

        with open(input_path, "wb") as f:
            f.write(uploaded_file.read())

        apply_dp_to_csv(input_path, output_path, epsilon=1.0)

        st.success("Differential Privacy applied to numeric columns!")
        df = pd.read_csv(output_path)
        st.subheader("Preview — DP-Protected Data")
        st.dataframe(df.head())

        with open(output_path, "rb") as f:
            st.download_button(
                "⬇ Download DP-Protected CSV",
                data=f,
                file_name="dp_protected_data.csv",
                mime="text/csv",
            )

st.divider()

# ---------- ML RISK ANALYSIS ----------
st.header("2️⃣ ML Re-Identification Risk Analysis")

st.markdown(
    "Upload **both the original dataset and its pseudonymized version** "
    "to estimate how hard it is for an attacker to link them using ML."
)

c1, c2 = st.columns(2)

orig_for_risk = c1.file_uploader("Original CSV", type=["csv"], key="risk_orig")
pseudo_for_risk = c2.file_uploader("Pseudonymized CSV", type=["csv"], key="risk_pseudo")

if st.button("📊 Run ML Risk Analysis"):
    if orig_for_risk is None or pseudo_for_risk is None:
        st.error("Please upload BOTH original and pseudonymized CSV files.")
    else:
        orig_path = "risk_original.csv"
        pseudo_path = "risk_pseudonymized.csv"

        with open(orig_path, "wb") as f:
            f.write(orig_for_risk.read())
        with open(pseudo_path, "wb") as f:
            f.write(pseudo_for_risk.read())

        res = run_risk_model(orig_path, pseudo_path)

        st.subheader("ML Re-Identification Risk Report")
        st.write(f"**Attack model accuracy:** `{res['accuracy']:.3f}`")
        st.write(f"**Risk level:** `{res['risk_level']}`")
        st.info(res["message"])
