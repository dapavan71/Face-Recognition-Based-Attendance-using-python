import streamlit as st
import time
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Attendance Dashboard", layout="wide")

ts = time.time()
date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")

st.title("📋 Real-time Attendance Viewer")

# Manual refresh button
if st.button("🔄 Refresh Attendance"):
    st.experimental_rerun()

# Load attendance
try:
    df = pd.read_csv("Attendance/Attendance_" + date + ".csv")
    st.dataframe(df)
    st.success(f"✅ Total records: {len(df)}")
except FileNotFoundError:
    st.warning(f"No attendance found for {date}.")
