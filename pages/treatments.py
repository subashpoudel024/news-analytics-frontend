import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

UNADDRESSED_TREATMENT_SCORE_API_URL = (
    "https://news-analytics-api.onrender.com/api/unaddressed-treatment-score"
)


st.title("Treatment Analytics")

# ---- Optional: date filter inputs ----
start_date = st.date_input("Start Date", value=None)
end_date = st.date_input("End Date", value=None)

params = {}
if start_date:
    params["start_date"] = start_date
if end_date:
    params["end_date"] = end_date

with st.spinner("Fetching analytics data..."):
    try:
        response = requests.get(UNADDRESSED_TREATMENT_SCORE_API_URL, params=params)
        data = response.json()
        st.write(data)
        score = data  # convert to percentage
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%"},
            title={"text": "Unaddressed Treatment Score"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "blue"},
                "steps": [
                    {"range": [0, 50], "color": "red"},
                    {"range": [50, 75], "color": "yellow"},
                    {"range": [75, 100], "color": "green"},
                ],
            },
        )
    )

    # Display in Streamlit
    st.plotly_chart(fig, use_container_width=True)
