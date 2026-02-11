

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")
st.title("📊 National Family Health Survey (NFHS) Dashboard")

# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    df = pd.read_excel("All India National Family Health Survey.xlsx")
    return df

df = load_data()

# ---------- CLEAN COLUMN NAMES ----------
df.columns = df.columns.str.strip()

# Identify indicator columns
id_cols = ["India/States/UTs", "Survey", "Area"]
indicator_cols = [col for col in df.columns if col not in id_cols]

# ---------- SIDEBAR FILTERS ----------
st.sidebar.header("Filters")

state_list = sorted(df["India/States/UTs"].unique())
selected_states = st.sidebar.multiselect(
    "Select State(s)/UT(s)",
    state_list,
    default=["India"]
)

survey_list = sorted(df["Survey"].unique())
selected_survey = st.sidebar.selectbox(
    "Select Survey",
    survey_list
)

area_list = sorted(df["Area"].unique())
selected_area = st.sidebar.selectbox(
    "Select Area",
    area_list
)

selected_indicator = st.sidebar.selectbox(
    "Select Indicator",
    indicator_cols
)

# ---------- FILTERED DATA ----------
filtered_df = df[
    (df["India/States/UTs"].isin(selected_states)) &
    (df["Survey"] == selected_survey) &
    (df["Area"] == selected_area)
]

# ---------- METRIC DISPLAY ----------
st.subheader("📌 Indicator Overview")

if not filtered_df.empty:
    cols = st.columns(len(selected_states))
    for i, state in enumerate(selected_states):
        state_val = filtered_df[
            filtered_df["India/States/UTs"] == state
        ][selected_indicator].values
        
        if len(state_val) > 0:
            cols[i].metric(
                label=state,
                value=round(float(state_val[0]), 2)
            )
else:
    st.warning("No data available for selected filters.")

# ---------- BAR COMPARISON ----------
st.subheader("📊 State Comparison")

comparison_df = df[
    (df["Survey"] == selected_survey) &
    (df["Area"] == selected_area)
][["India/States/UTs", selected_indicator]].dropna()

fig_bar = px.bar(
    comparison_df.sort_values(by=selected_indicator, ascending=False),
    x="India/States/UTs",
    y=selected_indicator,
    title=f"{selected_indicator} ({selected_survey}, {selected_area})"
)

fig_bar.update_layout(xaxis_tickangle=90)
st.plotly_chart(fig_bar, use_container_width=True)

# ---------- TREND ANALYSIS ----------
st.subheader("📈 Trend Across Surveys")

trend_df = df[
    (df["India/States/UTs"].isin(selected_states)) &
    (df["Area"] == selected_area)
][["India/States/UTs", "Survey", selected_indicator]].dropna()

if not trend_df.empty:
    fig_line = px.line(
        trend_df,
        x="Survey",
        y=selected_indicator,
        color="India/States/UTs",
        markers=True,
        title=f"Trend of {selected_indicator}"
    )
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Trend data not available.")

# ---------- TOP / BOTTOM STATES ----------
st.subheader("🏆 Top & Bottom Performing States")

top5 = comparison_df.sort_values(
    by=selected_indicator, ascending=False
).head(5)

bottom5 = comparison_df.sort_values(
    by=selected_indicator, ascending=True
).head(5)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🔝 Top 5")
    st.dataframe(top5, use_container_width=True)

with col2:
    st.markdown("### 🔻 Bottom 5")
    st.dataframe(bottom5, use_container_width=True)

# ---------- RAW DATA ----------
with st.expander("🔍 View Raw Data"):
    st.dataframe(df, use_container_width=True)
