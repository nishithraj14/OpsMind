import asyncio
import sys
import os
import datetime
import json
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from streamlit_autorefresh import st_autorefresh

# ---------------- FIX WINDOWS LOOP ----------------
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# ---------------- LOAD ENV ----------------
from dotenv import load_dotenv
load_dotenv()

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="OpsMind AI Control Center",
    layout="wide",
    page_icon="🚀"
)

st_autorefresh(interval=5000, key="refresh")

st.markdown("# 🚀 OpsMind AI Control Center")
st.caption(f"🟢 Live | {datetime.datetime.now().strftime('%H:%M:%S')}")

# ---------------- LOAD DATA ----------------
@st.cache_data(ttl=5)
def load_data():
    engine = create_engine(os.getenv("DATABASE_URL"))

    df = pd.read_sql(
        "SELECT * FROM feedback ORDER BY created_at DESC LIMIT 100",
        engine
    )

    if not df.empty:
        # 🔥 SAFE JSON PARSE
        df["alert"] = df["alert"].apply(
            lambda x: json.loads(x) if isinstance(x, str) else x
        )
        df["decision"] = df["decision"].apply(
            lambda x: json.loads(x) if isinstance(x, str) else x
        )

        df["service"] = df["alert"].apply(lambda x: x.get("service"))
        df["type"] = df["alert"].apply(lambda x: x.get("type"))
        df["root_cause"] = df["decision"].apply(lambda x: x.get("root_cause"))
        df["confidence"] = df["decision"].apply(lambda x: x.get("confidence"))

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"DB Error: {e}")
    st.stop()

# ---------------- METRICS ----------------
col1, col2, col3 = st.columns(3)

total = len(df)
success_rate = df["success"].mean() * 100 if total else 0
avg_conf = df["confidence"].mean() if total else 0

col1.metric("📦 Incidents", total)
col2.metric("✅ Accuracy", f"{success_rate:.1f}%")
col3.metric("📊 Avg Confidence", f"{avg_conf:.2f}")

# ---------------- STATUS ----------------
if success_rate > 80:
    st.success("System Healthy")
elif success_rate > 50:
    st.warning("Moderate Accuracy")
else:
    st.error("Low Accuracy")

st.divider()

# ---------------- OVERVIEW ----------------
st.subheader("🚨 Recent Incidents")

for _, row in df.head(5).iterrows():
    st.markdown(f"""
🔹 **{row['service']} | {row['type']}**  
Cause: {row['root_cause']}  
Confidence: `{row['confidence']}`
""")

st.divider()

# ---------------- CHARTS ----------------
colA, colB = st.columns(2)

with colA:
    st.subheader("Root Causes")
    if total:
        st.bar_chart(df["root_cause"].value_counts())

with colB:
    st.subheader("Confidence Trend")
    if total:
        st.line_chart(df["confidence"])

# ---------------- TABLE ----------------
st.subheader("📄 All Decisions")
st.dataframe(df, width="stretch")

# ---------------- FOOTER ----------------
st.caption("OpsMind AI • Agentic Incident Intelligence")