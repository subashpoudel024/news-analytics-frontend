import streamlit as st
import plotly.express as px
import pandas as pd
import requests
import plotly.graph_objects as go

POLICY_DISCUSSION_API_URL = (
    "https://news-analytics-api.onrender.com/api/policy-discussion"
)
POLICY_EFFECTIVENESS_API_URL = (
    "https://news-analytics-api.onrender.com/api/policy-effectiveness"
)
TOP_POLICIES_URL = "https://news-analytics-api.onrender.com/api/top-policies"
POLICY_TREND_URL = "https://news-analytics-api.onrender.com/api/policies-trend"
POLICY_SENTIMENT_TREND_URL = (
    "https://news-analytics-api.onrender.com/api/policies-sentiment-trend"
)
POLICIES_DISEASES_TREND_URL = (
    "https://news-analytics-api.onrender.com/api/policies-diseases-trend"
)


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
        response = requests.get(POLICY_DISCUSSION_API_URL, params=params)
        data = response.json()
        score = data[
            "policy_discussion_percentage"
        ]  # assuming the API returns this directly
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%"},
            title={"text": "Policy Discussion Percentage"},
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
    st.plotly_chart(fig, use_container_width=True)


# ---- Fetch data from API ----
with st.spinner("Fetching policy effectiveness data..."):
    try:
        response = requests.get(POLICY_EFFECTIVENESS_API_URL, params=params)
        data = response.json()
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

df = pd.DataFrame(data)


# Create bar chart (horizontal)
fig = px.bar(
    df,
    y="policy",
    x="effectiveness",
    orientation="h",
    color="effectiveness",
    color_continuous_scale="RdYlGn",
    title="Policy Effectiveness Perception",
    labels={"effectiveness": "Effectiveness Score", "policy": "Policy"},
)

fig.update_layout(
    height=600,
    bargap=0.75,
    xaxis_title="Effectiveness Score",
    yaxis_title="Policy",
    coloraxis_colorbar_title="Score",
)
fig.update_yaxes(showticklabels=False)
# fig.update_traces(marker_line_width=1, marker_line_color="black")

st.plotly_chart(fig, use_container_width=True)


# ---- Fetch data from API ----
with st.spinner("Fetching top policies data..."):
    try:
        response = requests.get(TOP_POLICIES_URL, params=params)
        data = response.json()
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()

    top_organizations_df = pd.DataFrame(
        list(data.items()), columns=["Policy", "Mentions"]
    )

    # Optional: sort by Mentions descending
    top_organizations_df = top_organizations_df.sort_values(
        by="Mentions", ascending=True
    )  # ascending for horizontal bar

    # Create horizontal bar chart
    fig = px.bar(
        top_organizations_df,
        x="Mentions",
        y="Policy",
        orientation="h",
        text="Mentions",
        title="Top Mentioned Policies",
    )

    # Display in Streamlit
    st.plotly_chart(fig, use_container_width=True)


with st.spinner("Fetching policy trend data..."):
    try:
        response = requests.get(POLICY_TREND_URL, params=params)
        data = response.json()
        policy_trend_df = pd.DataFrame(
            list(data.items()), columns=["date", "policy_count"]
        )
        policy_trend_df["date"] = pd.to_datetime(policy_trend_df["date"])

        # Plotly line chart
        fig = px.line(
            policy_trend_df,
            x="date",
            y="policy_count",
            title="Policy Trend Over Time",
            markers=True,
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Number of Policies Discussed",
            hovermode="x unified",
        )

        # Streamlit display
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()


with st.spinner("Fetching policy sentiment trend data..."):
    try:
        response = requests.get(POLICY_SENTIMENT_TREND_URL, params=params)
        data = response.json()
        sentiment_trend_df = pd.DataFrame(
            list(data.items()), columns=["date", "avg_sentiment"]
        )
        sentiment_trend_df["date"] = pd.to_datetime(sentiment_trend_df["date"])

        # Plotly line chart
        fig = px.line(
            sentiment_trend_df,
            x="date",
            y="avg_sentiment",
            title="Policy Sentiment Trend Over Time",
            markers=True,
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Average Sentiment Score",
            hovermode="x unified",
        )

        # Streamlit display
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Failed to connect to API: {e}")
        st.stop()


with st.spinner("Fetching policies-diseases trend data..."):
    response = requests.get(POLICIES_DISEASES_TREND_URL, params=params)
    data = response.json()
    # Extract dictionaries
    diseases = data["diseases_count"]
    policies = data["policies_count"]

    # Convert to DataFrame
    df_dis = pd.DataFrame(list(diseases.items()), columns=["date", "diseases"])
    df_pol = pd.DataFrame(list(policies.items()), columns=["date", "policies"])

    # Convert date to datetime
    df_dis["date"] = pd.to_datetime(df_dis["date"])
    df_pol["date"] = pd.to_datetime(df_pol["date"])

    # Merge
    df = df_dis.merge(df_pol, on="date")

    # Melt for plotly
    df_melt = df.melt(
        id_vars="date",
        value_vars=["diseases", "policies"],
        var_name="category",
        value_name="count",
    )

    # Plot
    fig = px.line(
        df_melt,
        x="date",
        y="count",
        color="category",
        markers=True,
        title="Diseases vs Policies Trend Over Time",
    )

    fig.update_layout(xaxis_title="Date", yaxis_title="Count", hovermode="x unified")

    st.plotly_chart(fig, use_container_width=True)


# ---- Fetch data from API ----
with st.spinner("Fetching policies-diseases trend data..."):
    response = requests.get(POLICIES_DISEASES_TREND_URL, params=params)
    data = response.json()
    df = pd.DataFrame(data)

    total_diseases = df["diseases_count"].sum()
    total_policies = df["policies_count"].sum()

    if total_diseases == 0:
        disease_policy_gap_score = 0.0
    else:
        disease_policy_gap_score = (
            (total_diseases - total_policies) / total_diseases
        ) * 100
    st.json({"disease_policy_gap_score": max(disease_policy_gap_score, 0)})
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=disease_policy_gap_score,
            number={"suffix": "%"},
            title={"text": "Disease-Policy Gap Score"},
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
    # Convert figure to PNG bytes
    img_bytes = fig.to_image(format="png")

    # Provide download button
    st.download_button(
        label="Download Chart as PNG",
        data=img_bytes,
        file_name="chart.png",
        mime="image/png",
    )
