import streamlit as st
import json

st.set_page_config(layout="wide")
st.title("Wikipedia Clickstream Dynamic Navigator")

# Load the pre-computed data
with open("dashboard_data.json", "r") as f:
    data = json.load(f)

# Search box
search_query = st.selectbox(
    "Start typing to search a topic...", 
    options=[""] + data["popular_articles"]
)

if search_query:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("↘️ Top Incoming Traffic Sources")
        incoming = data["incoming"].get(search_query, [])
        if incoming:
            for item in incoming:
                st.markdown(f"* **{item['prev'].replace('_', ' ')}**: {item['n']:,} clicks ({item['type']})")
        else:
            st.write("No incoming paths found in the top dataset.")
            
    with col2:
        st.subheader("↗️ Predicted Next-Page Route (Markov Chain)")
        outbound = data["outbound"].get(search_query, [])
        if outbound:
            for item in outbound:
                st.markdown(f"* **{item['curr'].replace('_', ' ')}**: {item['n']:,} clicks ({item['transition_probability']*100:.1f}% probability)")
        else:
            st.write("No outbound transitions found.")