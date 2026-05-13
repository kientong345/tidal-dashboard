import streamlit as st
import utils

st.set_page_config(
    page_title="Tide & Moon Dashboard", layout="wide", initial_sidebar_state="expanded"
)

# --- Sidebar: Station selector (shared across all pages) ---
st.sidebar.title("⚙️ Cài đặt")

station_options = {
    f"{name} ({sid})": sid for sid, name in utils.STATIONS.items()
}
selected_label = st.sidebar.selectbox(
    "🏢 Chọn trạm quan trắc",
    options=list(station_options.keys()),
    index=0,
)
st.session_state["station_id"] = station_options[selected_label]
st.session_state["station_name"] = selected_label

st.sidebar.caption(f"Station ID: `{st.session_state['station_id']}`")
st.sidebar.divider()

# --- Page navigation ---
home_page = st.Page("pages/home.py", title="Home", icon="🏠")
statistic_page = st.Page("pages/statistic.py", title="Statistic", icon="📊")
about_page = st.Page("pages/about.py", title="About", icon="ℹ️")

pg = st.navigation([home_page, statistic_page, about_page])
pg.run()
