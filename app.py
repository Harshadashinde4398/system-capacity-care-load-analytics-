
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="System Capacity & Care Load Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("System Capacity & Care Load Analytics")
st.subheader("Unaccompanied Children Care Program")

st.write(
    "This dashboard analyzes CBP custody, HHS care, "
    "transfers, discharges and total system load."
)

uploaded_file = st.file_uploader("Upload your CSV dataset", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df = df.dropna(how="all").drop_duplicates()

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    numeric_columns = [
        "Children apprehended and placed in CBP custody*",
        "Children in CBP custody",
        "Children transferred out of CBP custody",
        "Children in HHS Care",
        "Children discharged from HHS Care"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", "", regex=False),
            errors="coerce"
        )

    df = df.dropna(subset=["Date"] + numeric_columns)
    df = df.sort_values("Date").reset_index(drop=True)

    df["Total System Load"] = (
        df["Children in CBP custody"] + df["Children in HHS Care"]
    )

    st.success("Dataset uploaded and cleaned successfully!")

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    st.write("Total Records:", len(df))

    st.subheader("Key Performance Indicators")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Average System Load", f"{df['Total System Load'].mean():,.0f}")
    col2.metric("Maximum System Load", f"{df['Total System Load'].max():,.0f}")
    col3.metric("Average CBP Custody", f"{df['Children in CBP custody'].mean():,.0f}")
    col4.metric("Average HHS Care", f"{df['Children in HHS Care'].mean():,.0f}")

else:
    st.info("Please upload your CSV dataset.")
