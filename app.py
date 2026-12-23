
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

DATA_URL = "https://raw.githubusercontent.com/Harshadashinde4398/system-capacity-care-load-analytics-/main/HHS_Unaccompanied_Alien_Children_Program.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_URL)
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
        df["Children in CBP custody"] +
        df["Children in HHS Care"]
    )

    return df

try:
    df = load_data()

    st.success("Dataset loaded automatically from GitHub!")

    # DATE FILTER
    st.sidebar.header("Dashboard Filters")

    start_date, end_date = st.sidebar.date_input(
        "Select Date Range",
        value=(df["Date"].min().date(), df["Date"].max().date()),
        min_value=df["Date"].min().date(),
        max_value=df["Date"].max().date()
    )

    filtered_df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date)
    ].copy()

    if filtered_df.empty:
        st.warning("No records available for this date range.")
        st.stop()

    # METRIC FILTER
    metric_options = [
        "Total System Load",
        "Children in CBP custody",
        "Children in HHS Care",
        "Children apprehended and placed in CBP custody*",
        "Children transferred out of CBP custody",
        "Children discharged from HHS Care"
    ]

    selected_metric = st.sidebar.selectbox(
        "Select Metric",
        metric_options
    )

    # GRANULARITY FILTER
    granularity = st.sidebar.selectbox(
        "Select Analysis Period",
        ["Daily", "Monthly", "Yearly"]
    )

    st.subheader("Dataset Overview")
    st.write("Records in selected period:", len(filtered_df))

    # KPI CARDS
    st.subheader("Key Performance Indicators")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Average System Load",
        f"{filtered_df['Total System Load'].mean():,.0f}"
    )

    col2.metric(
        "Maximum System Load",
        f"{filtered_df['Total System Load'].max():,.0f}"
    )

    col3.metric(
        "Average CBP Custody",
        f"{filtered_df['Children in CBP custody'].mean():,.0f}"
    )

    col4.metric(
        "Average HHS Care",
        f"{filtered_df['Children in HHS Care'].mean():,.0f}"
    )

    # TREND ANALYSIS
    st.subheader(f"{selected_metric} Trend")

    chart_df = filtered_df.set_index("Date")[[selected_metric]]

    if granularity == "Monthly":
        chart_df = chart_df.resample("ME").mean()

    elif granularity == "Yearly":
        chart_df = chart_df.resample("YE").mean()

    st.line_chart(chart_df)

    # CBP VS HHS COMPARISON
    st.subheader("CBP Custody vs HHS Care")

    comparison_df = filtered_df.set_index("Date")[
        ["Children in CBP custody", "Children in HHS Care"]
    ]

    st.line_chart(comparison_df)

    # DATA TABLE
    st.subheader("Filtered Dataset")
    st.dataframe(filtered_df, use_container_width=True)

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
