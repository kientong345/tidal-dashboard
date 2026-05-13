import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import utils

# Get station from session state (set by app.py sidebar)
station_id = st.session_state.get("station_id", utils.DEFAULT_STATION_ID)
station_name = st.session_state.get("station_name", "The Battery, New York")


@st.cache_data
def load_dataset(sid):
    tidal_data = utils.fetch_tidal_dataset(station_id=sid)
    moon_data = utils.fetch_moon_dataset()

    if tidal_data is None or moon_data is None:
        st.error("Failed to load dataset from API.")
        st.stop()

    # Merge tidal (hourly) and moon (daily) data on the 'date' column
    dataset = tidal_data.merge(
        moon_data[["date", "moon_illumination"]], on="date", how="left"
    )
    return dataset


dataset = load_dataset(station_id)

tab1, tab2 = st.tabs(
    [
        "1. Illumination correlation",
        "2. Tidal cycle",
    ]
)

with tab1:
    st.subheader("Illumination Correlation")

    # Aggregate daily stats
    daily_tides = (
        dataset.groupby("date")
        .agg(
            daily_max=("water_level", "max"),
            daily_min=("water_level", "min"),
            moon_illumination=("moon_illumination", "mean"),
        )
        .reset_index()
    )
    daily_tides["tide_range"] = daily_tides["daily_max"] - daily_tides["daily_min"]
    daily_tides["date"] = pd.to_datetime(daily_tides["date"])
    daily_tides["year_month"] = daily_tides["date"].dt.to_period("M")
    daily_tides["day"] = daily_tides["date"].dt.day

    # Month selector
    available_months = sorted(daily_tides["year_month"].unique())
    month_labels = [str(m) for m in available_months]
    selected_label = st.select_slider(
        "Chọn tháng",
        options=month_labels,
        value=month_labels[len(month_labels) // 2],
    )
    selected_month = pd.Period(selected_label, freq="M")

    # Filter for selected month
    month_data = daily_tides[daily_tides["year_month"] == selected_month].sort_values(
        "day"
    )

    if month_data.empty:
        st.warning("Không có dữ liệu cho tháng này.")
    else:
        days = month_data["day"].values
        tide_range = month_data["tide_range"].values
        moon_illum = month_data["moon_illumination"].values
        num_days = selected_month.days_in_month

        # Map days to angles (day 1 = top, clockwise)
        angles = np.deg2rad((days - 1) * 360.0 / num_days)

        # Close tide curve
        angles_closed = np.append(angles, angles[0])
        tide_closed = np.append(tide_range, tide_range[0])

        fig, ax = plt.subplots(figsize=(7, 7), subplot_kw={"projection": "polar"})
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)

        # Tide range (cyan filled)
        color_water = "#00FFFF"
        ax.plot(
            angles_closed,
            tide_closed,
            color=color_water,
            linewidth=2,
            label="Biên độ triều",
        )
        ax.fill(angles_closed, tide_closed, color=color_water, alpha=0.15)

        # --- Moon illumination as outer color ring ---
        ring_inner = tide_range.max() * 1.15
        ring_height = tide_range.max() * 0.20
        bar_width = np.deg2rad(360.0 / num_days)

        for i, (a, illum) in enumerate(zip(angles, moon_illum)):
            gray_val = illum  # 0.0 = black (new moon), 1.0 = white (full moon)
            ax.bar(
                a,
                ring_height,
                width=bar_width,
                bottom=ring_inner,
                color=plt.cm.gray(gray_val),
                edgecolor="#333333",
                linewidth=0.3,
            )

        # Annotate key illumination values on the ring
        for i, (a, illum) in enumerate(zip(angles, moon_illum)):
            day_num = days[i]
            if illum >= 0.95:  # ~full moon
                ax.annotate(
                    f"🌕",
                    xy=(a, ring_inner + ring_height / 2),
                    ha="center",
                    va="center",
                    fontsize=10,
                )
            elif illum <= 0.05:  # ~new moon
                ax.annotate(
                    f"🌑",
                    xy=(a, ring_inner + ring_height / 2),
                    ha="center",
                    va="center",
                    fontsize=10,
                )
            elif 0.48 <= illum <= 0.52:  # ~half moon
                ax.annotate(
                    f"🌓",
                    xy=(a, ring_inner + ring_height / 2),
                    ha="center",
                    va="center",
                    fontsize=10,
                )

        # Set radial limit to include the ring
        ax.set_ylim(0, ring_inner + ring_height * 1.3)

        # Day tick labels (every 5 days + day 1)
        tick_days = [1] + list(range(5, num_days + 1, 5))
        tick_angles = [np.deg2rad((d - 1) * 360.0 / num_days) for d in tick_days]
        tick_labels = [f"Ngày {d}" for d in tick_days]
        ax.set_xticks(tick_angles)
        ax.set_xticklabels(tick_labels, color="white", fontsize=8)

        # Style
        ax.set_title(
            f"Biên độ triều & Pha Mặt Trăng — {selected_label}",
            color="white",
            fontsize=12,
            pad=20,
        )
        ax.tick_params(axis="y", labelcolor="gray", labelsize=8)
        ax.set_facecolor("#0e1117")
        fig.patch.set_facecolor("#0e1117")
        ax.spines["polar"].set_color("gray")
        ax.grid(color="gray", alpha=0.3)

        # Radial labels in meters (fix: set_ticks before set_ticklabels)
        r_ticks = np.array(ax.get_yticks())
        r_ticks = r_ticks[r_ticks <= tide_range.max() * 1.05]
        ax.yaxis.set_major_locator(mticker.FixedLocator(r_ticks))
        ax.set_yticklabels([f"{r:.1f}m" for r in r_ticks])

        # Legend with ring explanation
        from matplotlib.patches import Patch

        legend_elements = [
            plt.Line2D([0], [0], color=color_water, linewidth=2, label="Biên độ triều"),
            Patch(facecolor="white", edgecolor="gray", label="🌕 Trăng tròn (1.0)"),
            Patch(facecolor="gray", edgecolor="gray", label="🌓 Nửa trăng (0.5)"),
            Patch(facecolor="black", edgecolor="gray", label="🌑 Trăng mới (0.0)"),
        ]
        ax.legend(
            handles=legend_elements,
            loc="upper right",
            bbox_to_anchor=(1.45, 1.1),
            fontsize=8,
            facecolor="#1a1a2e",
            edgecolor="gray",
            labelcolor="white",
        )

        st.pyplot(fig)

        # Summary metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Biên độ triều TB", f"{tide_range.mean():.2f} m")
        col2.metric("Biên độ triều lớn nhất", f"{tide_range.max():.2f} m")
        col3.metric("Độ sáng TB", f"{moon_illum.mean():.2f}")

with tab2:
    st.subheader("Semidiurnal Tide")

    # Extract hour from datetime for polar mapping
    dataset["hour"] = dataset["datetime"].dt.hour

    # Date selector
    available_dates = sorted(dataset["date"].unique())
    selected_date = st.select_slider(
        "Chọn ngày",
        options=available_dates,
        value=available_dates[len(available_dates) // 2],
    )

    # Filter data for the selected date
    day_data = dataset[dataset["date"] == selected_date].sort_values("hour")

    if day_data.empty:
        st.warning("Không có dữ liệu cho ngày này.")
    else:
        hours = day_data["hour"].values
        water_levels = day_data["water_level"].values

        # Shift water levels so the minimum is at 0 (avoid negative radius)
        wl_min = water_levels.min()
        wl_shifted = water_levels - wl_min

        # Map hours to angles (0h = top, clockwise)
        angles = np.deg2rad(hours * 15)  # 360° / 24h = 15°/h

        # Close the curve by appending the first point
        angles_closed = np.append(angles, angles[0])
        wl_closed = np.append(wl_shifted, wl_shifted[0])

        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"projection": "polar"})

        # Start from top (North) and go clockwise
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)

        # Plot line + filled area
        color_cyan = "#00FFFF"
        ax.plot(angles_closed, wl_closed, color=color_cyan, linewidth=2)
        ax.fill(angles_closed, wl_closed, color=color_cyan, alpha=0.15)

        # Hour tick labels at every 3 hours
        tick_hours = list(range(0, 24, 3))
        tick_angles = [np.deg2rad(h * 15) for h in tick_hours]
        tick_labels = [f"{h:02d}:00" for h in tick_hours]
        ax.set_xticks(tick_angles)
        ax.set_xticklabels(tick_labels, color="white", fontsize=9)

        # Style
        ax.set_title(
            f"Mức triều ngày {selected_date}",
            color="white",
            fontsize=13,
            pad=20,
        )
        ax.tick_params(axis="y", labelcolor="gray", labelsize=8)
        ax.set_facecolor("#0e1117")
        fig.patch.set_facecolor("#0e1117")
        ax.spines["polar"].set_color("gray")
        ax.grid(color="gray", alpha=0.3)

        # Radial label: show actual water level values (fix: set_ticks first)
        r_ticks = ax.get_yticks()
        ax.yaxis.set_major_locator(mticker.FixedLocator(r_ticks))
        ax.set_yticklabels([f"{(r + wl_min):.1f}m" for r in r_ticks])

        st.pyplot(fig)

        # Summary metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Mực nước cao nhất", f"{water_levels.max():.2f} m")
        col2.metric("Mực nước thấp nhất", f"{water_levels.min():.2f} m")
        col3.metric("Biên độ triều", f"{water_levels.max() - water_levels.min():.2f} m")
