import json
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Wikipedia Clickstream Dynamic Navigator",
    page_icon="🧭",
    layout="wide",
)


@st.cache_data
def load_data(filepath: str = "dashboard_data.json") -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def format_title(raw_title: str) -> str:
    return raw_title.replace("_", " ") if raw_title else ""


def set_topic(topic: str) -> None:
    st.session_state["selected_topic"] = topic


data = load_data()
popular_articles = data.get("popular_articles", [])
article_set = set(popular_articles)

# Initialize session state for clickable navigation
if "selected_topic" not in st.session_state:
    st.session_state["selected_topic"] = ""

st.title("🧭 Wikipedia Clickstream Dynamic Navigator")

# Top controls
ctrl_col1, ctrl_col2 = st.columns([3, 1], vertical_alignment="bottom")

with ctrl_col1:
    # Ensure current session state value exists in options
    if (
        st.session_state["selected_topic"]
        and st.session_state["selected_topic"] not in article_set
    ):
        options = [""] + [st.session_state["selected_topic"]] + popular_articles
    else:
        options = [""] + popular_articles

    search_query = st.selectbox(
        "Start typing to search a topic...",
        options=options,
        key="selected_topic",
        format_func=format_title,
        placeholder="Choose a Wikipedia article...",
    )

with ctrl_col2:
    links_only = st.toggle(
        "Internal wiki links only",
        value=False,
        help="Hide external referrers such as other-search and other-empty.",
    )

if search_query:
    st.divider()
    st.header(format_title(search_query))

    col1, col2 = st.columns(2, gap="large")

    # --- LEFT COLUMN: INCOMING TRAFFIC ---
    with col1:
        st.subheader("↘️ Top Incoming Traffic Sources")
        incoming = data.get("incoming", {}).get(search_query, [])

        if links_only:
            incoming = [item for item in incoming if item.get("type") == "link"]

        if incoming:
            for idx, item in enumerate(incoming):
                prev_raw = item["prev"]
                prev_label = format_title(prev_raw)
                clicks = item["n"]
                ref_type = item["type"]

                row_text, row_btn = st.columns([4, 1], vertical_alignment="center")
                with row_text:
                    st.markdown(
                        f"**{prev_label}** — `{clicks:,}` clicks *({ref_type})*"
                    )
                with row_btn:
                    if prev_raw in article_set:
                        st.button(
                            "Open",
                            key=f"in_{search_query}_{prev_raw}_{idx}",
                            on_click=set_topic,
                            args=(prev_raw,),
                            use_container_width=True,
                        )
        else:
            st.info("No incoming paths found for the current filter.")

    # --- RIGHT COLUMN: OUTBOUND TRANSITIONS ---
    with col2:
        st.subheader("↗️ Predicted Next-Page Route (Markov Chain)")
        outbound = data.get("outbound", {}).get(search_query, [])

        if outbound:
            # Bar chart of transition probabilities
            chart_df = pd.DataFrame(
                [
                    {
                        "Target Article": format_title(item["curr"]),
                        "Probability (%)": round(
                            item["transition_probability"] * 100, 2
                        ),
                    }
                    for item in outbound
                ]
            ).set_index("Target Article")

            st.bar_chart(chart_df, horizontal=True)

            st.markdown("#### Jump to Next Predicted Page")
            for idx, item in enumerate(outbound):
                curr_raw = item["curr"]
                curr_label = format_title(curr_raw)
                clicks = item["n"]
                prob_pct = item["transition_probability"] * 100

                row_text, row_btn = st.columns([4, 1], vertical_alignment="center")
                with row_text:
                    st.markdown(
                        f"**{curr_label}** — `{clicks:,}` clicks (**{prob_pct:.1f}%**)"
                    )
                with row_btn:
                    if curr_raw in article_set:
                        st.button(
                            "Jump →",
                            key=f"out_{search_query}_{curr_raw}_{idx}",
                            on_click=set_topic,
                            args=(curr_raw,),
                            use_container_width=True,
                        )
                    else:
                        st.caption("End node")
        else:
            st.info("No outbound transitions found.")