import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==================================================
# PAGE CONFIGURATION
# ==================================================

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

METRIC_OPTIONS = [
    "Total System Load",
    "Children in CBP custody",
    "Children in HHS Care",
    "Children apprehended and placed in CBP custody*",
    "Children transferred out of CBP custody",
    "Children discharged from HHS Care",
    "Net Intake Pressure"
]

# ==================================================
# DARK MODERN UI
# ==================================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background-color: #111827;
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

.stButton button,
.stDownloadButton button,
.stFormSubmitButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
}

hr {
    border-color: #263650;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data(ttl=3600)
def load_data():

    try:
        data = pd.read_csv(
            DATA_URL,
            encoding="utf-8-sig"
        )
    except Exception:
        data = pd.read_csv(
            "HHS_Unaccompanied_Alien_Children_Program.csv",
            encoding="utf-8-sig"
        )

    data.columns = data.columns.astype(str).str.strip()

    required_columns = ["Date"] + NUMERIC_COLUMNS

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing columns: " + ", ".join(missing_columns)
        )

    data = data.dropna(how="all").copy()

    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    for col in NUMERIC_COLUMNS:
        data[col] = pd.to_numeric(
            data[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip(),
            errors="coerce"
        )

    data = data.dropna(subset=["Date"]).copy()

    data[NUMERIC_COLUMNS] = (
        data[NUMERIC_COLUMNS].fillna(0)
    )

    data = data.sort_values("Date").reset_index(drop=True)

    data["Total System Load"] = (
        data["Children in CBP custody"]
        + data["Children in HHS Care"]
    )

    data["Net Intake Pressure"] = (
        data["Children transferred out of CBP custody"]
        - data["Children discharged from HHS Care"]
    )

    data["7-Day Average"] = (
        data["Total System Load"]
        .rolling(window=7, min_periods=1)
        .mean()
    )

    return data


# ==================================================
# ERROR HANDLING
# ==================================================

try:
    df = load_data()

    if df.empty:
        st.error("Dataset contains no valid dated records.")
        st.stop()

except Exception as error:
    st.error(f"Dataset loading failed: {error}")
    st.stop()


# ==================================================
# HEADER
# ==================================================

st.title("📊 System Capacity & Care Load Analytics")

st.markdown("### Unaccompanied Children Care Program")

st.caption(
    "Monitor historical custody, care load, transfers, "
    "discharges and operational trends."
)

st.divider()

# ==================================================
# DATE RANGE
# ==================================================

minimum_date = df["Date"].min().date()
maximum_date = df["Date"].max().date()

# ==================================================
# SIDEBAR FILTERS
# ==================================================

st.sidebar.title("⚙️ Dashboard Filters")

if "applied_filters" not in st.session_state:
    st.session_state.applied_filters = {
        "start_date": minimum_date,
        "end_date": maximum_date,
        "metric": METRIC_OPTIONS[0],
        "granularity": "Daily"
    }

with st.sidebar.form("filter_form"):

    st.markdown("### 📅 Date Selection")

    start_date_input = st.date_input(
        "Start Date",
        value=st.session_state.applied_filters["start_date"],
        min_value=minimum_date,
        max_value=maximum_date
    )

    end_date_input = st.date_input(
        "End Date",
        value=st.session_state.applied_filters["end_date"],
        min_value=minimum_date,
        max_value=maximum_date
    )

    selected_metric_input = st.selectbox(
        "Select Metric",
        METRIC_OPTIONS,
        index=METRIC_OPTIONS.index(
            st.session_state.applied_filters["metric"]
        )
    )

    granularity_input = st.selectbox(
        "Analysis Period",
        ["Daily", "Monthly", "Yearly"],
        index=["Daily", "Monthly", "Yearly"].index(
            st.session_state.applied_filters["granularity"]
        )
    )

    apply_filters = st.form_submit_button(
        "🔍 Apply Filters",
        use_container_width=True
    )

if apply_filters:

    if start_date_input > end_date_input:
        st.sidebar.error(
            "Start date cannot be after end date."
        )

    else:
        st.session_state.applied_filters = {
            "start_date": start_date_input,
            "end_date": end_date_input,
            "metric": selected_metric_input,
            "granularity": granularity_input
        }

        st.sidebar.success("Filters applied successfully!")

# Use only applied filter values

filters = st.session_state.applied_filters

start_date = filters["start_date"]
end_date = filters["end_date"]
selected_metric = filters["metric"]
granularity = filters["granularity"]

# ==================================================
# FILTER DATA
# ==================================================

filtered_df = df[
    (df["Date"].dt.date >= start_date)
    & (df["Date"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning(
        "No records found for the selected date range. "
        "Please apply another date range."
    )
    st.stop()

filtered_df = filtered_df.sort_values("Date").reset_index(drop=True)

# ==================================================
# DATA AGGREGATION
# ==================================================

def aggregate_data(data, columns, period, method="mean"):

    temp = (
        data.set_index("Date")[columns]
        .sort_index()
    )

    if period == "Daily":
        return temp

    frequency = "MS" if period == "Monthly" else "YS"

    if method == "sum":
        result = temp.resample(frequency).sum()
    else:
        result = temp.resample(frequency).mean()

    return result.dropna(how="all")


# ==================================================
# DATASET OVERVIEW
# ==================================================

st.subheader("📁 Dataset Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Records", f"{len(df):,}")
c2.metric("Filtered Records", f"{len(filtered_df):,}")
c3.metric(
    "Selected Period",
    f"{start_date} to {end_date}"
)

st.divider()

# ==================================================
# FIVE PROJECT KEY PERFORMANCE INDICATORS
# ==================================================

st.subheader("📌 Five Key Performance Indicators")

# KPI 1: Total Children Under Care
latest_record = filtered_df.iloc[-1]

total_children_under_care = (
    latest_record["Children in CBP custody"]
    + latest_record["Children in HHS Care"]
)

# KPI 2: Net Intake Pressure
net_intake_pressure = (
    filtered_df["Children transferred out of CBP custody"].sum()
    - filtered_df["Children discharged from HHS Care"].sum()
)

# KPI 3: Care Load Volatility Index
hhs_mean = filtered_df["Children in HHS Care"].mean()
hhs_std = filtered_df["Children in HHS Care"].std()

care_load_volatility = (
    (hhs_std / hhs_mean) * 100
    if hhs_mean != 0 and not pd.isna(hhs_std)
    else 0
)

# KPI 4: Backlog Accumulation Rate
first_hhs = filtered_df.iloc[0]["Children in HHS Care"]
last_hhs = filtered_df.iloc[-1]["Children in HHS Care"]

elapsed_days = (
    filtered_df["Date"].max() - filtered_df["Date"].min()
).days

backlog_accumulation_rate = (
    (last_hhs - first_hhs) / elapsed_days
    if elapsed_days > 0
    else 0
)

# KPI 5: Discharge Offset Ratio
total_transfers = (
    filtered_df["Children transferred out of CBP custody"].sum()
)

total_discharges = (
    filtered_df["Children discharged from HHS Care"].sum()
)

discharge_offset_ratio = (
    (total_discharges / total_transfers) * 100
    if total_transfers != 0
    else 0
)

# Display KPI cards

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Total Children Under Care",
    f"{total_children_under_care:,.0f}"
)

k2.metric(
    "Net Intake Pressure",
    f"{net_intake_pressure:,.0f}"
)

k3.metric(
    "Care Load Volatility",
    f"{care_load_volatility:.2f}%"
)

k4.metric(
    "Backlog Accumulation Rate",
    f"{backlog_accumulation_rate:.2f}/day"
)

k5.metric(
    "Discharge Offset Ratio",
    f"{discharge_offset_ratio:.2f}%"
)

st.caption(
    "KPI values are calculated using the selected date range. "
    "Net Intake Pressure = Transfers − Discharges. "
    "Care Load Volatility = Standard Deviation / Mean × 100. "
    "Backlog Accumulation Rate = Change in HHS Care / Elapsed Days. "
    "Discharge Offset Ratio = Discharges / Transfers × 100."
)

st.divider()

# ==================================================
# CHART SETTINGS
# ==================================================

chart_template = "plotly_dark"

# ==================================================
# SYSTEM LOAD TREND
# ==================================================

st.subheader("📈 System Load Trend")

sum_metrics = [
    "Children apprehended and placed in CBP custody*",
    "Children transferred out of CBP custody",
    "Children discharged from HHS Care",
    "Net Intake Pressure"
]

trend_method = (
    "sum" if selected_metric in sum_metrics else "mean"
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

# ==================================================
# CBP VS HHS COMPARISON
# ==================================================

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

# ==================================================
# TRANSFER AND DISCHARGE ANALYSIS
# ==================================================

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

# ==================================================
# NET INTAKE PRESSURE
# ==================================================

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

# ==================================================
# ROLLING AVERAGE
# ==================================================

st.subheader("📉 System Load Moving Average")

fig5 = go.Figure()

fig5.add_trace(
    go.Scatter(
        x=filtered_df["Date"],
        y=filtered_df["Total System Load"],
        mode="lines",
        name="System Load"
    )
)

fig5.add_trace(
    go.Scatter(
        x=filtered_df["Date"],
        y=filtered_df["7-Day Average"],
        mode="lines",
        name="7-Observation Moving Average"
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

# ==================================================
# AVERAGE DAILY FLOW
# ==================================================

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

# ==================================================
# DATA EXPLORER
# ==================================================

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

st.caption(
    f"Showing {len(display_df):,} records"
)

st.dataframe(
    display_df,
    use_container_width=True,
    height=400
)

# ==================================================
# DOWNLOAD FILTERED DATA
# ==================================================

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="Filtered_System_Capacity_Data.csv",
    mime="text/csv"
)

# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "System Capacity & Care Load Analytics | "
    "Python • Pandas • Plotly • Streamlit"
)
