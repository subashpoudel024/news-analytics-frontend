import streamlit as st
import requests
import pandas as pd
import plotly.express as px

DISEASE_API_URL = (
    "https://news-analytics-api.onrender.com/api/disease-frequency-by-location"
)
AFFECTED_DISTRICTS_TREND_URL = (
    "https://news-analytics-api.onrender.com/api/affected-districts-trend"
)
DISEASE_TYPES_URL = "https://news-analytics-api.onrender.com/api/disease-types"


st.title("Disease Frequency by Affected Locations")

# ---- Optional: date filter inputs ----
start_date = st.date_input("Start Date", value=None)
end_date = st.date_input("End Date", value=None)

params = {}
if start_date:
    params["start_date"] = start_date
if end_date:
    params["end_date"] = end_date


# ---- Fetch data from API ----
with st.spinner("Fetching analytics data..."):
    try:
        response = requests.get(AFFECTED_DISTRICTS_TREND_URL, params=params)

        response.raise_for_status()
        data = response.json()

        # Convert API list response into DataFrame
        df = pd.DataFrame(data)

        # Convert week column to datetime
        df["week"] = pd.to_datetime(df["week"])

        # Create Plotly line chart
        fig = px.line(
            df,
            x="week",
            y="affected_districts_count",
            title="Affected District Counts Over Time (Weekly)",
            markers=True,
            hover_data=["affected_districts"],
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Number of Unique Districts",
            hovermode="x unified",
        )

        # Display in Streamlit
        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Failed to connect to API: {e}")

# ---- Fetch data from API ----
with st.spinner("Fetching analytics data..."):
    try:
        response = requests.get(DISEASE_TYPES_URL, params=params)
        data = response.json()
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()
    df = pd.DataFrame(list(data.items()), columns=["Category", "Count"])

    fig = px.pie(
        df,
        names="Category",
        values="Count",
        title="Disease Type Distribution",
        hole=0,
    )

    st.plotly_chart(fig, use_container_width=True)


# ---- Fetch data from API ----
with st.spinner("Fetching analytics data..."):
    try:
        response = requests.get(DISEASE_API_URL, params=params)
        data = response.json()
        # st.json(data)
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    rows = []
    for area in data["top_locations"]:
        location = area["location"]
        for disease, count in area["diseases"].items():
            rows.append([location, disease, count])

    df = pd.DataFrame(rows, columns=["Location", "Disease", "Count"])

    unique_locations = df["Location"].unique()

    for loc in unique_locations:
        loc_df = df[df["Location"] == loc]

        fig = px.bar(
            loc_df,
            x="Disease",
            y="Count",
            title=f"Diseases in {loc}",
            color="Disease",
        )

        st.plotly_chart(fig, use_container_width=True)
