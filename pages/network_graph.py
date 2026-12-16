import streamlit as st
import requests
import networkx as nx
import plotly.graph_objects as go
import math

# ============================================================
# API ENDPOINTS
# ============================================================
DISEASE_LOCATION_API_URL = (
    "https://news-analytics-api.onrender.com/api/disease-location-graph"
)
TREATMENT_SUPPLY_API_URL = (
    "https://news-analytics-api.onrender.com/api/treatment-supply-graph"
)
PUBLIC_POLICY_API_URL = (
    "https://news-analytics-api.onrender.com/api/public-policy-graph"
)

st.title("Health News Network Insights")

# ---- Date Filter Form ----
with st.form(key="date_filter_form"):
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=None)
    with col2:
        end_date = st.date_input("End Date", value=None)

    submit_button = st.form_submit_button(label="Load Graphs")

# Only proceed after the user submits the date range
if submit_button:
    params = {}
    if start_date:
        params["start_date"] = str(start_date)
    if end_date:
        params["end_date"] = str(end_date)

    # Helper function to render exact Plotly graphs from node-link JSON data
    def render_plotly_network(data, title_text):
        # Reconstruct NetworkX graph from JSON data
        G = nx.node_link_graph(data)

        # Calculate exact spring layout like in Colab
        pos = nx.spring_layout(G, k=0.7, iterations=120, seed=42, weight="weight")

        color_map = {
            "Location": "#FECB52",
            "Disease": "#00CC96",
            "Medicine": "#B6E880",
            "Hospital": "#FFA15A",
            "Treatment Status": "#AB63FA",
            "Organization": "#19D3F3",
            "Policy": "#FF97FF",
        }

        # Build Edge Traces
        edge_x = []
        edge_y = []
        for u, v, attrs in G.edges(data=True):
            if u in pos and v in pos:
                x0, y0 = pos[u]
                x1, y1 = pos[v]
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(width=0.8, color="#AAAAAA"),
            hoverinfo="none",
        )

        # Build Node Traces
        node_x = []
        node_y = []
        node_text = []
        node_color = []
        node_size = []

        for node, attrs in G.nodes(data=True):
            if node in pos:
                x, y = pos[node]
                node_x.append(x)
                node_y.append(y)

                n_type = attrs.get("node_type", "Unknown")
                label = attrs.get("label", str(node))
                degree = G.degree(node)
                weighted_degree = G.degree(node, weight="weight")

                node_text.append(
                    f"<b>{label}</b>"
                    f"<br>Type: {n_type}"
                    f"<br>Connections: {degree}"
                    f"<br>Weighted Score: {weighted_degree}"
                )

                node_color.append(color_map.get(n_type, "#999999"))
                node_size.append(12 + math.sqrt(max(degree, 1)) * 5)

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            hoverinfo="text",
            text=node_text,
            marker=dict(
                size=node_size, color=node_color, line=dict(width=1, color="#333333")
            ),
        )

        # Create Plotly Figure
        fig = go.Figure(data=[edge_trace, node_trace])

        fig.update_layout(
            title=dict(text=title_text, x=0.5),
            showlegend=False,
            hovermode="closest",
            margin=dict(b=20, l=20, r=20, t=60),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor="white",
            width=1000,
            height=800,
        )

        # Display metrics & Plotly chart in Streamlit
        col_m1, col_m2 = st.columns(2)
        col_m1.metric("Total Nodes", G.number_of_nodes())
        col_m2.metric("Total Edges", G.number_of_edges())

        st.plotly_chart(fig, use_container_width=True)

    # ============================================================
    # 1. GEOGRAPHIC HOTSPOT NETWORK
    # ============================================================
    st.subheader("1. Geographic Hotspot Network (Disease ↔ Location)")
    with st.spinner("Fetching disease-location graph data..."):
        try:
            response = requests.get(DISEASE_LOCATION_API_URL, params=params)
            data = response.json()
            render_plotly_network(
                data, "Geographic Hotspot Network (Diseases & Locations)"
            )
        except Exception as e:
            st.error(f"Failed to connect to API or render graph: {e}")

    # ============================================================
    # 2. TREATMENT & SUPPLY ECOSYSTEM
    # ============================================================
    st.subheader("2. Treatment & Supply Ecosystem (Disease ↔ Medicine ↔ Hospital)")
    with st.spinner("Fetching treatment and supply ecosystem data..."):
        try:
            response = requests.get(TREATMENT_SUPPLY_API_URL, params=params)
            data = response.json()
            render_plotly_network(
                data, "Treatment & Supply Ecosystem (Diseases, Medicines & Hospitals)"
            )
        except Exception as e:
            st.error(f"Failed to connect to API or render graph: {e}")

    # ============================================================
    # 3. PUBLIC POLICY & GOVERNANCE WEB
    # ============================================================
    st.subheader("3. Public Policy & Governance Web (Policy ↔ Organization ↔ Disease)")
    with st.spinner("Fetching public policy & governance graph data..."):
        try:
            response = requests.get(PUBLIC_POLICY_API_URL, params=params)
            data = response.json()
            render_plotly_network(
                data,
                "Public Policy & Governance Web (Policies, Organizations & Diseases)",
            )
        except Exception as e:
            st.error(f"Failed to connect to API or render graph: {e}")
else:
    st.info(
        "Please select your date range above and click **Load Graphs** to generate the networks."
    )
