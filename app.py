import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Global Temperature Explorer", page_icon="🌍", layout="wide")
st.title("Global Temperature Trend Explorer")

st.markdown(
    """
    Explore a public dataset of global annual temperature anomalies.

    Data source: [datasets/global-temp on GitHub](https://github.com/datasets/global-temp).
    """
)

DATA_URL = (
    "https://raw.githubusercontent.com/datasets/global-temp/master/data/annual.csv"
)

@st.cache_data
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df = df.dropna()
    df["Year"] = df["Year"].astype(int)
    df = df.sort_values(["Source", "Year"])
    return df

with st.spinner("Loading data..."):
    data = load_data(DATA_URL)

source_options = data["Source"].unique().tolist()
selected_source = st.selectbox("Select data source", source_options, index=0)
source_data = data[data["Source"] == selected_source].copy()

col1, col2, col3 = st.columns(3)
col1.metric("First year", source_data["Year"].min())
col2.metric("Last year", source_data["Year"].max())
col3.metric(
    "Anomaly change",
    f"{source_data.iloc[-1]['Mean'] - source_data.iloc[0]['Mean']:+.3f} °C",
)

st.markdown("---")

source_data["RollingMean"] = source_data["Mean"].rolling(window=10, min_periods=1).mean()

line_chart = px.line(
    source_data,
    x="Year",
    y="Mean",
    title=f"Annual Global Mean Temperature Anomaly ({selected_source})",
    labels={"Mean": "Temperature anomaly (°C)", "Year": "Year"},
    template="plotly_white",
)
line_chart.update_traces(mode="lines+markers")
line_chart.update_layout(hovermode="x unified")

roll_chart = px.line(
    source_data,
    x="Year",
    y="RollingMean",
    title=f"10-Year Rolling Average ({selected_source})",
    labels={"RollingMean": "Rolling mean anomaly (°C)", "Year": "Year"},
    template="plotly_white",
)
roll_chart.update_traces(mode="lines")
roll_chart.update_layout(hovermode="x unified")

comparison_chart = px.line(
    data,
    x="Year",
    y="Mean",
    color="Source",
    title="Source comparison of global temperature anomalies",
    labels={"Mean": "Temperature anomaly (°C)", "Year": "Year", "Source": "Data source"},
    template="plotly_white",
)
comparison_chart.update_traces(mode="lines")
comparison_chart.update_layout(hovermode="x unified")

st.plotly_chart(line_chart, width="stretch")

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(roll_chart, width="stretch")
with col2:
    st.plotly_chart(comparison_chart, width="stretch")

st.markdown("### Trend details")

if st.checkbox("Show raw data table"):
    st.dataframe(source_data.reset_index(drop=True))

st.markdown(
    """
    ## About this demo
    This app uses a public dataset of global annual temperature anomalies.
    It is built with Streamlit, and can be deployed instantly on Streamlit Community Cloud.
    """
)
