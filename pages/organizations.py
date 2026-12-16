import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ORGANIZATION_INFLUENCE_API_URL = (
    "https://news-analytics-api.onrender.com/api/organization-influence"
)
TOP_ORGANIZATIONS_URL = "https://news-analytics-api.onrender.com/api/top-organizations"

st.title("Organizations Analytics")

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
        response = requests.get(ORGANIZATION_INFLUENCE_API_URL, params=params)
        data = response.json()
        st.json(data)
        score = data["organization_influence_score"] * 100  # convert to percentage
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%"},
            title={"text": "Organization Influence Score"},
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


with st.spinner("Fetching organizations coverage data..."):
    try:
        response = requests.get(TOP_ORGANIZATIONS_URL, params=params)
        data = response.json()
        st.json(data)

    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    top_organizations_df = pd.DataFrame(
        list(data.items()), columns=["Organization", "Mentions"]
    )

    # Optional: sort by Mentions descending
    top_organizations_df = top_organizations_df.sort_values(
        by="Mentions", ascending=True
    )  # ascending for horizontal bar

    # Create horizontal bar chart
    fig = px.bar(
        top_organizations_df,
        x="Mentions",
        y="Organization",
        orientation="h",
        text="Mentions",
        title="Top Mentioned Organizations",
    )

    # Display in Streamlit
    st.plotly_chart(fig, use_container_width=True)
