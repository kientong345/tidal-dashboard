import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import utils

# Get station from session state (set by app.py sidebar)
station_id = st.session_state.get("station_id", utils.DEFAULT_STATION_ID)
station_name = st.session_state.get("station_name", "The Battery, New York")

st.title("🌊 Thủy triều hôm nay")
st.caption(f"Dữ liệu từ NOAA — {station_name}")


@st.cache_data(ttl=3600)
def load_today(sid):
    return utils.fetch_today_water_level(station_id=sid)


data = load_today(station_id)

if data is None:
    st.error("Không thể tải dữ liệu từ NOAA API.")
    st.stop()

# --- Top metrics row ---
st.subheader("📊 Tổng quan")

col1, col2, col3 = st.columns(3)

with col1:
    if data["current"] is not None:
        st.metric("Mực nước hiện tại", f"{data['current']:.2f} m")
    else:
        st.metric("Mực nước hiện tại", "N/A")

with col2:
    if data["highs"]:
        peak = max(data["highs"], key=lambda h: h["water_level"])
        st.metric(
            "Đỉnh triều cao nhất",
            f"{peak['water_level']:.2f} m",
            delta=peak["time"].strftime("%H:%M GMT"),
        )
    else:
        st.metric("Đỉnh triều cao nhất", "N/A")

with col3:
    if data["lows"]:
        trough = min(data["lows"], key=lambda l: l["water_level"])
        st.metric(
            "Đáy triều thấp nhất",
            f"{trough['water_level']:.2f} m",
            delta=trough["time"].strftime("%H:%M GMT"),
            delta_color="inverse",
        )
    else:
        st.metric("Đáy triều thấp nhất", "N/A")

st.divider()

# --- High/Low tide schedule ---
st.subheader("🕐 Lịch triều trong ngày")

tide_col1, tide_col2 = st.columns(2)

with tide_col1:
    st.markdown("#### 🔺 Triều cao (High Tide)")
    if data["highs"]:
        for i, h in enumerate(data["highs"], 1):
            st.markdown(
                f"**Lần {i}** — `{h['time'].strftime('%H:%M')}` GMT "
                f"&nbsp;→&nbsp; **{h['water_level']:.2f} m**"
            )
    else:
        st.info("Chưa có dữ liệu triều cao.")

with tide_col2:
    st.markdown("#### 🔻 Triều thấp (Low Tide)")
    if data["lows"]:
        for i, l in enumerate(data["lows"], 1):
            st.markdown(
                f"**Lần {i}** — `{l['time'].strftime('%H:%M')}` GMT "
                f"&nbsp;→&nbsp; **{l['water_level']:.2f} m**"
            )
    else:
        st.info("Chưa có dữ liệu triều thấp.")

st.divider()

# --- Hourly water level chart ---
st.subheader("📈 Biểu đồ mực nước theo giờ")

hourly_df = data["hourly"]

if hourly_df is not None and not hourly_df.empty:
    fig, ax = plt.subplots(figsize=(10, 4))

    # Main water level line
    color_cyan = "#00FFFF"
    ax.plot(
        hourly_df["datetime"],
        hourly_df["water_level"],
        color=color_cyan,
        linewidth=2,
        marker="o",
        markersize=4,
        label="Mực nước",
    )
    ax.fill_between(
        hourly_df["datetime"],
        hourly_df["water_level"],
        alpha=0.1,
        color=color_cyan,
    )

    # Mark high tides
    for h in data["highs"]:
        ax.axvline(h["time"], color="#FF6B6B", linestyle="--", alpha=0.6, linewidth=1)
        ax.annotate(
            f"▲ {h['water_level']:.2f}m",
            xy=(h["time"], h["water_level"]),
            xytext=(0, 15),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color="#FF6B6B",
            fontweight="bold",
        )

    # Mark low tides
    for l in data["lows"]:
        ax.axvline(l["time"], color="#4ECDC4", linestyle="--", alpha=0.6, linewidth=1)
        ax.annotate(
            f"▼ {l['water_level']:.2f}m",
            xy=(l["time"], l["water_level"]),
            xytext=(0, -20),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color="#4ECDC4",
            fontweight="bold",
        )

    ax.set_ylabel("Mực nước (m)", color="white")
    ax.set_xlabel("Thời gian (GMT)", color="white")
    ax.tick_params(colors="gray")
    ax.set_facecolor("#0e1117")
    fig.patch.set_facecolor("#0e1117")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("gray")
    ax.spines["left"].set_color("gray")
    ax.grid(axis="y", color="gray", alpha=0.2)

    plt.xticks(rotation=45)
    fig.tight_layout()
    st.pyplot(fig)
else:
    st.warning("Chưa có dữ liệu mực nước theo giờ cho hôm nay.")
