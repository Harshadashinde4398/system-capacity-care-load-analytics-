
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="System Capacity & Care Load Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# DARK MODERN UI
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

.stApp {
    background: #0b1120;
    color: #edf4ff;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #101b2d;
    border-right: 1px solid #26364d;
}

.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #f1f5f9 !important;
    font-family: 'Space Grotesk', sans-serif;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#192940,#111c2f);
    border: 1px solid #2b3d56;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 8px 25px rgba(0,0,0,.2);
}

[data-testid="stMetricLabel"] {
    color: #9fb1ca !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 700;
}

.stButton button, .stDownloadButton button {
    background: #0d9488;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton button:hover, .stDownloadButton button:hover {
    background: #14b8a6;
    color: white;
}

div[data-baseweb="select"] > div {
    background: #16243a;
    border-color: #34445d;
}

hr {
    border-color: #26364d;
}

.hero {
    background: linear-gradient(110deg,#142b3d,#172746,#20264a);
    padding: 28px;
    border-radius: 20px;
    border: 1px solid #30445e;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 34px;
    margin-bottom: 8px;
}

.hero p {
    color: #a8bad2;
    font-size: 15px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #edf4ff;
    margin-top: 18px;
    margin-bottom: 12px;
}

.section-subtitle {
    color: #91a3bd;
    font-size: 13px;
    margin-bottom: 15px;
}

[data-testid="stTabs"] button {
    color: #a8bad2;
    font-weight: 600;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #2dd4bf;
}

[data-testid="stDataFrame"] {
    border: 1px solid #2b3d56;
    border-radius: 12px;
}

.stDateInput input {
    background: #16243a;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_data():

    url = "https://raw.githubusercontent.com/Harshadashinde4398/system-capacity-care-load-analytics-/main/HHS_Unaccompanied_Alien_Children_Program.csv"

    data = pd.read_csv(url)

    data = data.drop_duplicates()
    data = data.dropna(how="all")

    data["Date"] = pd.to_datetime(
        data["Date"], errors="coerce"
    )

    numeric_columns = [
        "Children apprehended and placed in CBP custody*",
        "Children in CBP custody",
        "Children transferred out of CBP custody",
        "Children in HHS Care",
        "Children discharged from HHS Care"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data = data.dropna(
        subset=["Date"] + numeric_columns
    )

    data["Total System Load"] = (
        data["Children in CBP custody"] +
        data["Children in HHS Care"]
    )

    data["Transfer–Discharge Difference"] = (
        data["Children transferred out of CBP custody"] -
        data["Children discharged from HHS Care"]
    )

    return data.sort_values(
        "Date"
    ).reset_index(drop=True)


# Load dataset safely
try:
    df = load_data()

except Exception as e:
    st.error("Unable to load the dataset.")
    st.write("Please check the GitHub CSV file and its URL.")
    st.code(str(e))
    st.stop()


if df.empty:
    st.error("The dataset is empty.")
    st.stop()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

with st.sidebar:

    st.markdown("## 📊 SYSTEM ANALYTICS")
    st.caption("CAPACITY & CARE LOAD MONITORING")

    st.divider()

    st.markdown("### ⚙️ Dashboard Filters")

    # Separate date selectors to avoid date-range errors

    start_date = st.date_input(
        "📅 Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date,
        key="start_date"
    )

    end_date = st.date_input(
        "📅 End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date,
        key="end_date"
    )

    if start_date > end_date:
        st.warning("Start date cannot be after end date.")

    metric = st.selectbox(
        "📈 Select Main Metric",
        [
            "Total System Load",
            "Children in CBP custody",
            "Children in HHS Care",
            "Children apprehended and placed in CBP custody*",
            "Children transferred out of CBP custody",
            "Children discharged from HHS Care"
        ]
    )

    period = st.selectbox(
        "🗓️ Analysis Period",
        ["Daily", "Monthly", "Yearly"],
        index=1
    )

    st.divider()

    st.markdown("### About Project")

    st.caption(
        "An interactive data analytics dashboard "
        "to explore system capacity, custody and care trends."
    )


# ==========================================
# FILTER DATA
# ==========================================

if start_date > end_date:
    st.stop()

filtered = df[
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
].copy()

if filtered.empty:
    st.warning("No data available for the selected date range.")
    st.stop()


# ==========================================
# HERO HEADER
# ==========================================

st.markdown(f"""
<div class="hero">
    <h1>System Capacity & Care Load Analytics</h1>
    <p>
        Unaccompanied Children Care Program |
        Interactive Data Analytics Dashboard
    </p>
    <p>
        📅 {start_date.strftime('%d %b %Y')}
        — {end_date.strftime('%d %b %Y')}
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# DATASET OVERVIEW
# ==========================================

st.markdown(
    '<div class="section-title">📌 Dataset Overview</div>',
    unsafe_allow_html=True
)

a, b, c = st.columns(3)

with a:
    st.metric("Total Records", f"{len(df):,}")

with b:
    st.metric("Filtered Records", f"{len(filtered):,}")

with c:
    st.metric(
        "Available Date Range",
        f"{min_date:%b %Y} – {max_date:%b %Y}"
    )


# ==========================================
# KPI CARDS
# ==========================================

st.markdown(
    '<div class="section-title">📊 Key Performance Indicators</div>',
    unsafe_allow_html=True
)

avg_load = filtered["Total System Load"].mean()
max_load = filtered["Total System Load"].max()
avg_cbp = filtered["Children in CBP custody"].mean()
avg_hhs = filtered["Children in HHS Care"].mean()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Average System Load", f"{avg_load:,.0f}")
k2.metric("Peak System Load", f"{max_load:,.0f}")
k3.metric("Average CBP Custody", f"{avg_cbp:,.0f}")
k4.metric("Average HHS Care", f"{avg_hhs:,.0f}")


# ==========================================
# AGGREGATION
# ==========================================

stock_columns = [
    "Children in CBP custody",
    "Children in HHS Care"
]

flow_columns = [
    "Children apprehended and placed in CBP custody*",
    "Children transferred out of CBP custody",
    "Children discharged from HHS Care"
]

frequency = {
    "Daily": "D",
    "Monthly": "MS",
    "Yearly": "YS"
}[period]


def aggregate_stock(data, columns):

    indexed = data.set_index("Date")[columns]

    if period == "Daily":
        return indexed

    return indexed.resample(frequency).mean()


def aggregate_flow(data, columns):

    indexed = data.set_index("Date")[columns]

    if period == "Daily":
        return indexed

    return indexed.resample(frequency).sum(min_count=1)


# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "📈 Trends & Comparison",
    "🔄 Operational Analysis",
    "📋 Data Explorer"
])


# ==========================================
# TAB 1: TRENDS
# ==========================================

with tab1:

    st.markdown(
        '<div class="section-title">📈 Trend Analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Explore changes in the selected metric over time.'
        '</div>',
        unsafe_allow_html=True
    )

    if metric in flow_columns:
        trend = aggregate_flow(filtered, [metric])
    else:
        trend = aggregate_stock(filtered, [metric])

    trend = trend.reset_index()

    fig = px.line(
        trend,
        x="Date",
        y=metric,
        markers=True,
        color_discrete_sequence=["#2dd4bf"],
        template="plotly_dark"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=6)
    )

    fig.update_layout(
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#dce8f8",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.markdown("### CBP vs HHS Care Comparison")

        comparison = aggregate_stock(
            filtered, stock_columns
        ).reset_index()

        comparison_long = comparison.melt(
            id_vars="Date",
            var_name="Care Category",
            value_name="Children"
        )

        comparison_long["Care Category"] = (
            comparison_long["Care Category"].replace({
                "Children in CBP custody": "CBP Custody",
                "Children in HHS Care": "HHS Care"
            })
        )

        fig2 = px.line(
            comparison_long,
            x="Date",
            y="Children",
            color="Care Category",
            markers=True,
            color_discrete_sequence=[
                "#60a5fa",
                "#2dd4bf"
            ],
            template="plotly_dark"
        )

        fig2.update_layout(
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    with right:

        st.markdown("### Care Distribution")

        latest = filtered.sort_values(
            "Date"
        ).iloc[-1]

        pie_data = pd.DataFrame({
            "Category": ["CBP Custody", "HHS Care"],
            "Children": [
                latest["Children in CBP custody"],
                latest["Children in HHS Care"]
            ]
        })

        fig3 = px.pie(
            pie_data,
            names="Category",
            values="Children",
            hole=0.65,
            color_discrete_sequence=[
                "#60a5fa",
                "#2dd4bf"
            ],
            template="plotly_dark"
        )

        fig3.update_layout(
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.caption(
            f"Latest selected record: "
            f"{latest['Date'].strftime('%d %B %Y')}"
        )


# ==========================================
# TAB 2: OPERATIONAL ANALYSIS
# ==========================================

with tab2:

    st.markdown(
        '<div class="section-title">🔄 Operational Flow Analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Understand apprehensions, transfers and discharges.'
        '</div>',
        unsafe_allow_html=True
    )

    flow_data = aggregate_flow(
        filtered, flow_columns
    ).reset_index()

    flow_long = flow_data.melt(
        id_vars="Date",
        var_name="Flow Category",
        value_name="Children"
    )

    flow_long["Flow Category"] = (
        flow_long["Flow Category"].replace({
            flow_columns[0]: "New CBP Apprehensions",
            flow_columns[1]: "Transfers from CBP",
            flow_columns[2]: "HHS Discharges"
        })
    )

    flow_fig = px.bar(
        flow_long,
        x="Date",
        y="Children",
        color="Flow Category",
        barmode="group",
        color_discrete_sequence=[
            "#a78bfa",
            "#60a5fa",
            "#fbbf24"
        ],
        template="plotly_dark"
    )

    flow_fig.update_layout(
        height=420,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified"
    )

    st.plotly_chart(
        flow_fig,
        use_container_width=True
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.markdown("### Average Daily Flow")

        average_flow = filtered[
            flow_columns
        ].mean().reset_index()

        average_flow.columns = [
            "Flow Category",
            "Average Daily Count"
        ]

        average_flow["Flow Category"] = (
            average_flow["Flow Category"].replace({
                flow_columns[0]: "New CBP Apprehensions",
                flow_columns[1]: "Transfers from CBP",
                flow_columns[2]: "HHS Discharges"
            })
        )

        avg_fig = px.bar(
            average_flow,
            x="Average Daily Count",
            y="Flow Category",
            orientation="h",
            text_auto=",.0f",
            color="Flow Category",
            color_discrete_sequence=[
                "#a78bfa",
                "#60a5fa",
                "#fbbf24"
            ],
            template="plotly_dark"
        )

        avg_fig.update_layout(
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )

        st.plotly_chart(
            avg_fig,
            use_container_width=True
        )

    with right:

        st.markdown("### Transfer vs Discharge Difference")

        difference = aggregate_flow(
            filtered,
            ["Transfer–Discharge Difference"]
        ).reset_index()

        diff_fig = px.bar(
            difference,
            x="Date",
            y="Transfer–Discharge Difference",
            color_discrete_sequence=["#2dd4bf"],
            template="plotly_dark"
        )

        diff_fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="#94a3b8"
        )

        diff_fig.update_layout(
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            diff_fig,
            use_container_width=True
        )

        st.caption(
            "This is the difference between two separate flow "
            "measures, not a complete net intake calculation."
        )

    st.markdown("### Flow Summary")

    st.dataframe(
        average_flow.round(2),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 3: DATA EXPLORER
# ==========================================

with tab3:

    st.markdown(
        '<div class="section-title">📋 Data Explorer</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Search, inspect and download the filtered dataset.'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "🔍 Search records",
        placeholder="Enter a value to search..."
    )

    display_data = filtered.copy()

    if search:

        mask = display_data.astype(str).apply(
            lambda col: col.str.contains(
                search,
                case=False,
                na=False
            )
        ).any(axis=1)

        display_data = display_data[mask]

    st.caption(
        f"Showing {len(display_data):,} records"
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
        height=450
    )

    csv = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered Dataset",
        data=csv,
        file_name="System_Capacity_Filtered_Data.csv",
        mime="text/csv"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#71839e;
    padding:15px;
    font-size:13px;
">
    SYSTEM CAPACITY & CARE LOAD ANALYTICS<br>
    Interactive Data Analytics Dashboard
</div>
""", unsafe_allow_html=True)
