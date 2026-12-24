import streamlit as st
import pandas as pd
import numpy as np

# PAGE CONFIGURATION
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

# LOAD DATASET FROM GITHUB
DATA_URL = (
    "https://raw.githubusercontent.com/"
    "Harshadashinde4398/system-capacity-care-load-analytics-/"
    "main/HHS_Unaccompanied_Alien_Children_Program.csv"
)


@st.cache_data
def load_data():

    df = pd.read_csv(DATA_URL)

    df = df.dropna(how="all").drop_duplicates()

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    numeric_columns = [
        "Children apprehended and placed in CBP custody*",
        "Children in CBP custody",
        "Children transferred out of CBP custody",
        "Children in HHS Care",
        "Children discharged from HHS Care"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(
                ",", "", regex=False
            ),
            errors="coerce"
        )

    df = df.dropna(
        subset=["Date"] + numeric_columns
    )

    df = df.sort_values("Date").reset_index(drop=True)

    df["Total System Load"] = (
        df["Children in CBP custody"]
        + df["Children in HHS Care"]
    )

    return df


# TIME PERIOD AGGREGATION
def aggregate_data(data, columns, method, granularity):

    chart_data = data.set_index("Date")[columns].sort_index()

    if granularity == "Daily":
        return chart_data

    if granularity == "Monthly":
        frequency = "MS"

    else:
        frequency = "YS"

    if method == "sum":
        result = chart_data.resample(frequency).sum()
    else:
        result = chart_data.resample(frequency).mean()

    return result.dropna(how="all")


try:

    df = load_data()

    st.success("Dataset loaded automatically from GitHub!")

    # SIDEBAR FILTERS
    st.sidebar.header("Dashboard Filters")

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(
            df["Date"].min().date(),
            df["Date"].max().date()
        ),
        min_value=df["Date"].min().date(),
        max_value=df["Date"].max().date()
    )

    if isinstance(date_range, (tuple, list)):

        if len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date = end_date = date_range[0]

    else:
        start_date = end_date = date_range

    filtered_df = df[
        (df["Date"].dt.date >= start_date)
        & (df["Date"].dt.date <= end_date)
    ].copy()

    if filtered_df.empty:
        st.warning("No records available for this date range.")
        st.stop()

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

    granularity = st.sidebar.selectbox(
        "Select Analysis Period",
        ["Daily", "Monthly", "Yearly"]
    )

    # COLUMN GROUPS
    stock_columns = [
        "Children in CBP custody",
        "Children in HHS Care"
    ]

    flow_columns = [
        "Children apprehended and placed in CBP custody*",
        "Children transferred out of CBP custody",
        "Children discharged from HHS Care"
    ]

    # DATASET OVERVIEW
    st.subheader("Dataset Overview")

    col1, col2 = st.columns(2)

    col1.metric("Total Records", len(df))
    col2.metric("Filtered Records", len(filtered_df))

    # KEY PERFORMANCE INDICATORS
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

    # SELECTED METRIC TREND
    st.subheader(f"{selected_metric} Trend")

    if selected_metric in flow_columns:
        selected_method = "sum"
    else:
        selected_method = "mean"

    trend_df = aggregate_data(
        filtered_df,
        [selected_metric],
        selected_method,
        granularity
    )

    st.line_chart(trend_df)

    # CBP VS HHS COMPARISON
    st.subheader("CBP Custody vs HHS Care")

    comparison_df = aggregate_data(
        filtered_df,
        stock_columns,
        "mean",
        granularity
    )

    st.line_chart(comparison_df)

    # INTAKE, TRANSFER AND DISCHARGE ANALYSIS
    st.subheader("Intake, Transfer and Discharge Analysis")

    st.write(f"{granularity} Flow Analysis")

    flow_chart_df = aggregate_data(
        filtered_df,
        flow_columns,
        "sum",
        granularity
    )

    st.line_chart(flow_chart_df)

    # AVERAGE DAILY FLOW
    st.write("Average Daily Flow")

    flow_summary = (
        filtered_df[flow_columns]
        .mean()
        .reset_index()
    )

    flow_summary.columns = [
        "Flow Category",
        "Average Daily Count"
    ]

    st.bar_chart(
        flow_summary.set_index("Flow Category")
    )

    st.subheader("Flow Summary")

    st.dataframe(
        flow_summary,
        use_container_width=True
    )

    # NET INTAKE PRESSURE
    st.subheader("Net Intake Pressure")

    filtered_df["Net Intake Pressure"] = (
        filtered_df["Children transferred out of CBP custody"]
        - filtered_df["Children discharged from HHS Care"]
    )

    pressure_df = aggregate_data(
        filtered_df,
        ["Net Intake Pressure"],
        "sum",
        granularity
    )

    st.line_chart(pressure_df)

    # FILTERED DATASET
    st.subheader("Filtered Dataset")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # DOWNLOAD FILTERED DATA
    csv_data = filtered_df.to_csv(index=False)

    st.download_button(
        label="Download Filtered Dataset",
        data=csv_data,
        file_name="Filtered_System_Capacity_Data.csv",
        mime="text/csv"
    )

except Exception as e:

    st.error(f"Unable to load dataset: {e}")
