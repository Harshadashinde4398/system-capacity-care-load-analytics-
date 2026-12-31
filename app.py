
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="System Capacity Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "Harshadashinde4398/system-capacity-care-load-analytics-/"
    "main/HHS_Unaccompanied_Alien_Children_Program.csv"
)

NUMERIC_COLUMNS = [
    "Children apprehended and placed in CBP custody*",
    "Children in CBP custody",
    "Children transferred out of CBP custody",
    "Children in HHS Care",
    "Children discharged from HHS Care"
]

# --------------------------------------------------
# DARK DASHBOARD DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #e5e7eb;
}
[data-testid="stSidebar"] {
    background: #111827;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #f8fafc !important;
}
p, label {
    color: #cbd5e1;
}
[data-testid="stMetric"] {
    background: #172238;
    border: 1px solid #263650;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}
[data-testid="stMetricValue"] {
    color: #f8fafc !important;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #263650;
    border-radius: 10px;
}
.stButton button, .stDownloadButton button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 8px;
}
hr {
    border-color: #263650;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

@st.cache_data(ttl=3600)
def load_data():

    # First try GitHub
    try:
        data = pd.read_csv(
            DATA_URL,
            encoding="utf-8-sig"
        )
    except Exception:
        # Fallback to CSV uploaded in the repository/app folder
        data = pd.read_csv(
            "HHS_Unaccompanied_Alien_Children_Program.csv",
            encoding="utf-8-sig"
        )

    # Clean column names
    data.columns = data.columns.astype(str).str.strip()

    # Check required columns
    required_columns = ["Date"] + NUMERIC_COLUMNS

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing columns in CSV: " +
            ", ".join(missing_columns)
        )

    # Remove completely empty rows only
    data = data.dropna(how="all").copy()

    # Convert date
    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    # Convert numeric columns safely
    for col in NUMERIC_COLUMNS:
        data[col] = (
            data[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
        )

        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    # Remove rows only when Date is invalid
    data = data.dropna(subset=["Date"]).copy()

    # Missing numeric values should not delete valid dated records
    data[NUMERIC_COLUMNS] = (
        data[NUMERIC_COLUMNS].fillna(0)
    )

    # Sort records
    data = data.sort_values("Date").reset_index(drop=True)

    # Calculate total system load
    data["Total System Load"] = (
        data["Children in CBP custody"]
        + data["Children in HHS Care"]
    )

    # Calculate net intake pressure
    data["Net Intake Pressure"] = (
        data["Children transferred out of CBP custody"]
        - data["Children discharged from HHS Care"]
    )

    # Calculate rolling average
    data["7-Day Average"] = (
        data["Total System Load"]
        .rolling(window=7, min_periods=1)
        .mean()
    )

    return data


# --------------------------------------------------
# LOAD DATA WITH ERROR HANDLING
# --------------------------------------------------

try:
    df = load_data()

    if df.empty:
        st.error(
            "The CSV was loaded, but it contains no valid dated records. "
            "Please check the Date column in your CSV."
        )
        st.stop()

except Exception as error:
    st.error(f"Dataset loading failed: {error}")
    st.info(
        "Check that the CSV file exists in your GitHub repository "
        "and that its filename is correct."
    )
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📊 System Capacity & Care Load Analytics")

st.markdown(
    "### Unaccompanied Children Care Program"
)

st.caption(
    "Monitor historical custody, care load, transfers, "
    "discharges and operational trends."
)

st.divider()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("⚙️ Dashboard Filters")

st.sidebar.markdown("### Date Selection")

minimum_date = df["Date"].min().date()
maximum_date = df["Date"].max().date()

start_date = st.sidebar.date_input(
    "Start Date",
    value=minimum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="start_date"
)

end_date = st.sidebar.date_input(
    "End Date",
    value=maximum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="end_date"
)

if start_date > end_date:
    st.sidebar.error("Start date cannot be after end date.")
    st.stop()

filtered_df = df[
    (df["Date"].dt.date >= start_date)
    & (df["Date"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No records found for the selected date range.")
    st.stop()

st.sidebar.markdown("---")

metric_options = [
    "Total System Load",
    "Children in CBP custody",
    "Children in HHS Care",
    "Children apprehended and placed in CBP custody*",
    "Children transferred out of CBP custody",
    "Children discharged from HHS Care",
    "Net Intake Pressure"
]

selected_metric = st.sidebar.selectbox(
    "Select Metric",
    metric_options
)

granularity = st.sidebar.selectbox(
    "Analysis Period",
    ["Daily", "Monthly", "Yearly"]
)

st.sidebar.markdown("---")
st.sidebar.caption(f"Available records: {len(df):,}")


# --------------------------------------------------
# DATA AGGREGATION
# --------------------------------------------------

def aggregate_data(data, columns, period, method="mean"):

    temp = data.set_index("Date")[columns].sort_index()

    if period == "Daily":
        return temp

    if period == "Monthly":
        frequency = "MS"
    else:
        frequency = "YS"

    if method == "sum":
        result = temp.resample(frequency).sum()
    else:
        result = temp.resample(frequency).mean()

    return result.dropna(how="all")


# --------------------------------------------------
# DATASET OVERVIEW
# --------------------------------------------------

st.subheader("📁 Dataset Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Records", f"{len(df):,}")
c2.metric("Filtered Records", f"{len(filtered_df):,}")
c3.metric(
    "Reporting Period",
    f"{minimum_date} to {maximum_date}"
)

st.divider()


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("📌 Key Performance Indicators")

avg_load = filtered_df["Total System Load"].mean()
max_load = filtered_df["Total System Load"].max()
avg_cbp = filtered_df["Children in CBP custody"].mean()
avg_hhs = filtered_df["Children in HHS Care"].mean()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Average System Load", f"{avg_load:,.0f}")
k2.metric("Maximum System Load", f"{max_load:,.0f}")
k3.metric("Average CBP Custody", f"{avg_cbp:,.0f}")
k4.metric("Average HHS Care", f"{avg_hhs:,.0f}")

st.divider()


# --------------------------------------------------
# CHART CONFIGURATION
# --------------------------------------------------

chart_template = "plotly_dark"

# --------------------------------------------------
# SYSTEM LOAD TREND
# --------------------------------------------------

st.subheader("📈 System Load Trend")

trend_method = (
    "sum" if selected_metric in [
        "Children apprehended and placed in CBP custody*",
        "Children transferred out of CBP custody",
        "Children discharged from HHS Care",
        "Net Intake Pressure"
    ]
    else "mean"
)

trend_df = aggregate_data(
    filtered_df,
    [selected_metric],
    granularity,
    trend_method
)

fig = px.line(
    trend_df.reset_index(),
    x="Date",
    y=selected_metric,
    markers=True,
    title=f"{selected_metric} - {granularity} Analysis"
)

fig.update_layout(
    template=chart_template,
    height=420,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# CBP VS HHS COMPARISON
# --------------------------------------------------

st.subheader("⚖️ CBP Custody vs HHS Care")

comparison_columns = [
    "Children in CBP custody",
    "Children in HHS Care"
]

comparison_df = aggregate_data(
    filtered_df,
    comparison_columns,
    granularity,
    "mean"
)

fig2 = px.line(
    comparison_df.reset_index(),
    x="Date",
    y=comparison_columns,
    markers=True,
    title="CBP and HHS Care Comparison"
)

fig2.update_layout(
    template=chart_template,
    height=420,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb",
    hovermode="x unified"
)

st.plotly_chart(fig2, use_container_width=True)


# --------------------------------------------------
# TRANSFER AND DISCHARGE ANALYSIS
# --------------------------------------------------

st.subheader("🔄 Intake, Transfer and Discharge")

flow_columns = [
    "Children apprehended and placed in CBP custody*",
    "Children transferred out of CBP custody",
    "Children discharged from HHS Care"
]

flow_df = aggregate_data(
    filtered_df,
    flow_columns,
    granularity,
    "sum"
)

fig3 = px.bar(
    flow_df.reset_index(),
    x="Date",
    y=flow_columns,
    barmode="group",
    title=f"Operational Flow - {granularity}"
)

fig3.update_layout(
    template=chart_template,
    height=430,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb"
)

st.plotly_chart(fig3, use_container_width=True)


# --------------------------------------------------
# NET INTAKE PRESSURE
# --------------------------------------------------

st.subheader("📊 Net Intake Pressure")

pressure_df = aggregate_data(
    filtered_df,
    ["Net Intake Pressure"],
    granularity,
    "sum"
)

fig4 = px.area(
    pressure_df.reset_index(),
    x="Date",
    y="Net Intake Pressure",
    title="Transfers Minus Discharges"
)

fig4.update_layout(
    template=chart_template,
    height=380,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb"
)

st.plotly_chart(fig4, use_container_width=True)


# --------------------------------------------------
# ROLLING AVERAGE
# --------------------------------------------------

st.subheader("📉 System Load Moving Average")

fig5 = go.Figure()

fig5.add_trace(
    go.Scatter(
        x=filtered_df["Date"],
        y=filtered_df["Total System Load"],
        mode="lines",
        name="Daily System Load"
    )
)

fig5.add_trace(
    go.Scatter(
        x=filtered_df["Date"],
        y=filtered_df["7-Day Average"],
        mode="lines",
        name="7-Day Moving Average"
    )
)

fig5.update_layout(
    template=chart_template,
    height=400,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb",
    hovermode="x unified"
)

st.plotly_chart(fig5, use_container_width=True)


# --------------------------------------------------
# FLOW SUMMARY
# --------------------------------------------------

st.subheader("📋 Average Daily Flow")

flow_summary = (
    filtered_df[flow_columns]
    .mean()
    .reset_index()
)

flow_summary.columns = [
    "Flow Category",
    "Average Daily Count"
]

fig6 = px.bar(
    flow_summary,
    x="Flow Category",
    y="Average Daily Count",
    title="Average Daily Operational Flow",
    text_auto=".0f"
)

fig6.update_layout(
    template=chart_template,
    height=380,
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e5e7eb",
    xaxis_tickangle=-20
)

st.plotly_chart(fig6, use_container_width=True)


# --------------------------------------------------
# DATA EXPLORER
# --------------------------------------------------

st.divider()
st.subheader("🔍 Data Explorer")

search_text = st.text_input(
    "Search in dataset",
    placeholder="Search for a date or value..."
)

display_df = filtered_df.copy()

if search_text:
    mask = display_df.astype(str).apply(
        lambda column: column.str.contains(
            search_text,
            case=False,
            na=False
        )
    ).any(axis=1)

    display_df = display_df[mask]

st.caption(f"Showing {len(display_df):,} records")

st.dataframe(
    display_df,
    use_container_width=True,
    height=400
)


# --------------------------------------------------
# DOWNLOAD DATA
# --------------------------------------------------

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="Filtered_System_Capacity_Data.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "System Capacity & Care Load Analytics | "
    "Developed using Python, Pandas, Plotly and Streamlit"
)
