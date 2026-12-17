import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from config import SPEED_LIMIT

st.set_page_config(page_title="Smart Traffic Dashboard", layout="wide")

st.title("🚦 Smart Traffic Dashboard")
st.markdown("Monitor and analyze vehicle speed logs with filtering and export options.")

with sqlite3.connect("traffic_data.db") as conn:
    df = pd.read_sql_query(
        "SELECT * FROM vehicle_log",
        conn,
    ) if conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='vehicle_log'"
    ).fetchone() else pd.DataFrame(columns=["id", "timestamp", "speed"])

if df.empty:
    st.info("No vehicle speed logs found in traffic_data.db.")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
df = df.dropna(subset=["timestamp", "speed"]).sort_values("timestamp")
df["Date"] = df["timestamp"].dt.date

if df.empty:
    st.info("No valid vehicle speed logs available.")
    st.stop()

st.sidebar.header("🔎 Filter Logs")

selected_date = st.sidebar.selectbox("📅 Select Date", df["Date"].unique())

min_speed = int(df["speed"].min())
max_speed = int(df["speed"].max())
if min_speed < max_speed:
    selected_speed = st.sidebar.slider(
        "⚡ Speed Range (km/h)",
        min_value=min_speed,
        max_value=max_speed,
        value=(min_speed, max_speed),
    )
else:
    st.sidebar.info(f"⚡ Speed: {min_speed} km/h")
    selected_speed = (min_speed, max_speed)

filtered_df = df[
    (df["Date"] == selected_date) & (df["speed"].between(*selected_speed))
].copy()

log_file = "fine_log.txt"
if st.sidebar.button("🗑️ Clear Logs"):
    with open(log_file, "w", encoding="utf-8"):
        pass
    st.sidebar.success("Logs cleared!")

st.subheader(f"📄 Vehicle Speed Logs for {selected_date}")
st.dataframe(filtered_df)

csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download CSV",
    data=csv,
    file_name=f"traffic_data_{selected_date}.csv",
    mime="text/csv",
)

if filtered_df.empty:
    st.info("No records match the selected date and speed range.")
    st.stop()

st.subheader("📈 Speed Over Time")
st.line_chart(filtered_df.set_index("timestamp")["speed"])

st.subheader("📊 Speed Distribution")
labels = ["0–40", "41–60", "61–80", "81+"]
bins = [-1, 40, 60, 80, float("inf")]
filtered_df["range"] = pd.cut(filtered_df["speed"], bins=bins, labels=labels)
range_counts = filtered_df["range"].value_counts()
range_counts = range_counts[range_counts > 0]

if not range_counts.empty:
    fig, ax = plt.subplots()
    range_counts.plot.pie(autopct="%1.1f%%", startangle=90, ax=ax)
    ax.set_ylabel("")
    st.pyplot(fig)
    plt.close(fig)

overspeed_count = int((filtered_df["speed"] > SPEED_LIMIT).sum())
st.metric(f"🚨 Overspeeding Vehicles (>{SPEED_LIMIT} km/h)", overspeed_count)
st.metric("⚡ Average Speed", f"{filtered_df['speed'].mean():.2f} km/h")
