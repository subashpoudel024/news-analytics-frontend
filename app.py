# import streamlit as st
# import matplotlib.pyplot as plt

# st.title("News Analytics app")

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Nepali Health News Analytics — Project Overview",
    page_icon="🩺",
    layout="wide",
)

PROJECT_OVERVIEW = """1. The project
What it is. A backend system that turns Nepali health news into structured data and serves analytics on it through a web API. It reads the Health section of The Kathmandu Post\xa0
Objective. Health news is free text, so it is hard to ask questions like "Which districts are affected by outbreaks?", "Which hospitals and organizations appear most?" or "How is the media portraying a health policy?". The project converts each article into structured fields so these questions become simple calculations that a dashboard can display.
Deliverables
1. A scraper that collects article text and dates, and updates only new or changed articles.
2. An LLM extraction pipeline (LangGraph, 11 steps, Groq-hosted gpt-oss-120b) that turns each article into about 40 fields: topic, sentiment, diseases, hospitals, organizations, persons, medicines, policies, affected districts, and whether treatment is described.
3. A structured dataset (structured_data.csv, mirrored on Hugging Face).
4. A FastAPI service with 18 analytics endpoints, deployed to a Hugging Face Space by a GitHub Action.
Pipeline in one line: website → scraper → duplicate check → LLM extraction → dataset → pandas → API endpoints → JSON for a dashboard. Only the extraction step uses an LLM; the API only reads the saved table."""

ENDPOINTS_INTRO = """2. The endpoints: what each does, what it represents, how it is built
How all endpoints work. At startup, the API loads the CSV into one pandas table. Every endpoint accepts start_date and end_date and filters articles by their last-updated date. Each endpoint then counts, averages or links the columns the LLM created. All figures describe how the news writes about health, not real-world measurements."""

SECTION_A_TITLE = "A. Rankings and distributions"
SECTION_A_ROWS = [
    {
        "Endpoint": "/top-hospitals",
        "What it shows": "The 5 most mentioned hospitals\xa0",
        "How it is built": "Counts every hospital name in the hospitals lists. Note: it ignores the date filter.",
    },
    {
        "Endpoint": "/top-organizations",
        "What it shows": "The 5 most mentioned organizations\xa0",
        "How it is built": "Same counting method on organizations.",
    },
    {
        "Endpoint": "/top-policies",
        "What it shows": "The 5 most mentioned policies\xa0",
        "How it is built": "Same counting method on policies.",
    },
    {
        "Endpoint": "/disease-types",
        "What it shows": "How many articles are about Physical, Mental or Both kinds of illness\xa0",
        "How it is built": "Counts the disease_type label the LLM gave each article.",
    },
]

SECTION_B_TITLE = "B. Geography"
SECTION_B_ROWS = [
    {
        "Endpoint": "/affected-districts-trend",
        "What it shows": "For each week, which Nepal districts appear in health news, and how many",
        "How it is built": "The LLM maps every place in an article to a district. Articles are grouped by week and the districts merged.",
    },
    {
        "Endpoint": "/disease-frequency-by-location",
        "What it shows": "The 10 districts with the most disease reporting, and which diseases appear in each\xa0",
        "How it is built": "The LLM lists diseases per district. Each (district, disease) pair is counted.",
    },
]

SECTION_C_TITLE = "C. Policy"
SECTION_C_ROWS = [
    {
        "Endpoint": "/policy-discussion",
        "What it shows": "The percentage of articles that mention a policy\xa0",
        "How it is built": "Articles with at least one policy ÷ all articles.",
    },
    {
        "Endpoint": "/policy-effectiveness",
        "What it shows": "The average tone toward each policy, from -1 (negative) to +1 (positive)",
        "How it is built": "The LLM scores each policy in each article. The scores are averaged per policy. It uses the media tone to score the effectiveness.",
    },
    {
        "Endpoint": "/policies-trend",
        "What it shows": "How many articles mention policies per week",
        "How it is built": "Counts policy-mentioning articles per time bucket.",
    },
    {
        "Endpoint": "/policies-sentiment-trend",
        "What it shows": "How the tone of policy coverage changes over time",
        "How it is built": "Averages policy scores per article, then per time bucket.",
    },
    {
        "Endpoint": "/policies-diseases-trend",
        "What it shows": "Disease mentions versus policy mentions over time",
        "How it is built": "Sums both counts per time bucket, so they can be plotted together.",
    },
]

SECTION_D_TITLE = "D. Gap scores (single indicator values)"
SECTION_D_ROWS = [
    {
        "Endpoint": "/hospital-coverage",
        "What it shows": "The share of articles that name a hospital",
        "How it is built": "Articles with a hospital ÷ all articles.",
    },
    {
        "Endpoint": "/organization-influence",
        "What it shows": "The share of articles that name an organization\xa0",
        "How it is built": "Articles with an organization ÷ all articles.",
    },
    {
        "Endpoint": "/medicine-gap-score",
        "What it shows": "How much more often diseases are mentioned than medicines\xa0",
        "How it is built": "(diseases − medicines) ÷ diseases × 100, from total mention counts.",
    },
    {
        "Endpoint": "/unaddressed-treatment-score",
        "What it shows": "The share of disease mentions where the article does not describe treatment\xa0",
        "How it is built": "The LLM labels each disease as addressed, not addressed or to be addressed. Score = (all diseases − addressed) ÷ all diseases × 100.",
    },
]

SECTION_E_INTRO = """E. Network graphs
These return nodes and weighted links, ready to draw as a network. A link means two things were mentioned in the same article, not that one causes or treats the other."""
SECTION_E_ROWS = [
    {
        "Endpoint": "/disease-location-graph",
        "What it shows": "Which diseases connect to which districts. Thick links and big nodes show hotspots.",
        "How it is built": "Districts and diseases become nodes. Every district-disease pair in an article adds weight to a link.",
    },
    {
        "Endpoint": "/treatment-supply-graph",
        "What it shows": "For each disease: the medicines and hospitals named with it, and whether treatment is described",
        "How it is built": "Nodes are diseases, medicines, hospitals and treatment status. Items in the same article are linked.",
    },
    {
        "Endpoint": "/public-policy-graph",
        "What it shows": "Which organizations and policies are discussed together with which diseases",
        "How it is built": "Nodes are diseases, organizations and policies. Items in the same article are linked.",
    },
]

ALL_SECTIONS = [
    (SECTION_A_TITLE, None, SECTION_A_ROWS),
    (SECTION_B_TITLE, None, SECTION_B_ROWS),
    (SECTION_C_TITLE, None, SECTION_C_ROWS),
    (SECTION_D_TITLE, None, SECTION_D_ROWS),
    (SECTION_E_INTRO, SECTION_E_INTRO, SECTION_E_ROWS),
]


def render_verbatim_block(text: str) -> None:
    st.markdown(text.replace("\n", "  \n"))


def render_section_table(rows: list[dict[str, str]]) -> None:
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)


st.title("Nepali Health News Structured Analytics")

tab_project, tab_endpoints, tab_raw = st.tabs(
    ["1. The project", "2. The endpoints", "Exact verbatim text"]
)

with tab_project:
    render_verbatim_block(PROJECT_OVERVIEW)

with tab_endpoints:
    render_verbatim_block(ENDPOINTS_INTRO)
    st.divider()

    category_filter = st.selectbox(
        "Filter endpoint group",
        options=[
            "All groups",
            SECTION_A_TITLE,
            SECTION_B_TITLE,
            SECTION_C_TITLE,
            SECTION_D_TITLE,
            SECTION_E_INTRO,
        ],
    )
    search_query = st.text_input(
        "Search endpoints, descriptions, or implementation notes"
    )

    for section_heading, section_note, rows in ALL_SECTIONS:
        if category_filter != "All groups" and category_filter != section_heading:
            continue

        if search_query.strip():
            q = search_query.strip().lower()
            filtered_rows = [
                r
                for r in rows
                if q in r["Endpoint"].lower()
                or q in r["What it shows"].lower()
                or q in r["How it is built"].lower()
            ]
        else:
            filtered_rows = rows

        if not filtered_rows:
            continue

        if section_heading == SECTION_E_INTRO:
            render_verbatim_block(SECTION_E_INTRO)
        else:
            st.subheader(section_heading)

        render_section_table(filtered_rows)

with tab_raw:
    full_verbatim = "\n".join(
        [
            PROJECT_OVERVIEW,
            ENDPOINTS_INTRO,
            SECTION_A_TITLE,
            *[
                f"{r['Endpoint']} | {r['What it shows']} | {r['How it is built']}"
                for r in SECTION_A_ROWS
            ],
            SECTION_B_TITLE,
            *[
                f"{r['Endpoint']} | {r['What it shows']} | {r['How it is built']}"
                for r in SECTION_B_ROWS
            ],
            SECTION_C_TITLE,
            *[
                f"{r['Endpoint']} | {r['What it shows']} | {r['How it is built']}"
                for r in SECTION_C_ROWS
            ],
            SECTION_D_TITLE,
            *[
                f"{r['Endpoint']} | {r['What it shows']} | {r['How it is built']}"
                for r in SECTION_D_ROWS
            ],
            SECTION_E_INTRO,
            *[
                f"{r['Endpoint']} | {r['What it shows']} | {r['How it is built']}"
                for r in SECTION_E_ROWS
            ],
        ]
    )
    st.text_area("Complete verbatim text", value=full_verbatim, height=600)
