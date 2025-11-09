# streamlit_app.py
import streamlit as st
import requests
import os
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import tempfile

load_dotenv()
BACKEND = "http://127.0.0.1:8000"

# === PAGE CONFIG ===
st.set_page_config(page_title="Zero-Click CRM", layout="wide")
st.markdown("""
<style>
    .main {background: linear-gradient(135deg, #667eea, #764ba2);}
    .stButton>button {background: #ff6b6b; color: white; font-weight: bold; border-radius: 8px;}
    .stTextArea > div > div > textarea {font-size: 1rem;}
    .css-1v0mbdj {font-family: 'Segoe UI', sans-serif;}
</style>
""", unsafe_allow_html=True)

st.title("Zero-Click CRM")
st.markdown("**Voice + Email → Auto CRM. No typing. No clicks.**")

# === COLUMNS ===
c1, c2 = st.columns(2)

# === VOICE UPLOAD ===
with c1:
    st.subheader("Voice Note")
    voice_file = st.file_uploader("Drop MP3/WAV", type=["mp3", "wav"], key="voice")

    if voice_file:
        # Save to temp file (Windows-safe)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp.write(voice_file.read())
            tmp_path = tmp.name

        with st.spinner("Transcribing + extracting..."):
            try:
                with open(tmp_path, "rb") as f:
                    files = {"file": f}
                    r = requests.post(f"{BACKEND}/ingest/voice", files=files, timeout=30)
                os.unlink(tmp_path)  # cleanup

                if r.status_code == 200:
                    st.success("Contact added!")
                    st.json(r.json(), expanded=False)
                else:
                    st.error(f"Backend error: {r.status_code}")
                    st.code(r.text)
            except Exception as e:
                st.error(f"Upload failed: {e}")
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

# === EMAIL INPUT ===
with c2:
    st.subheader("Email Body")
    email_text = st.text_area("Paste email", height=120, key="email")
    if st.button("Process Email"):
        with st.spinner("Extracting..."):
            try:
                r = requests.post(f"{BACKEND}/ingest/email", data={"body": email_text}, timeout=10)
                if r.status_code == 200:
                    st.success("Contact added!")
                    st.json(r.json(), expanded=False)
                else:
                    st.error(f"Error: {r.status_code}")
                    st.code(r.text)
            except Exception as e:
                st.error(f"Failed: {e}")

# === AI INSIGHTS ===
st.markdown("---")
st.subheader("AI Insights")
query = st.text_input("Ask: CTOs last month? Deals > $50k?", key="search")

if query:
    with st.spinner("Searching CRM..."):
        try:
            r = requests.get(f"{BACKEND}/search", params={"q": query}, timeout=10)
            if r.status_code == 200:
                data = r.json().get("results", [])
                if data:
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True)
                    if "deal_value" in df.columns:
                        fig, ax = plt.subplots(figsize=(6, 4))
                        df["deal_value"].dropna().hist(ax=ax, bins=10, color="#ff6b6b", alpha=0.8)
                        ax.set_title("Deal Value Distribution")
                        ax.set_xlabel("Deal Value ($)")
                        ax.set_ylabel("Count")
                        st.pyplot(fig)
                else:
                    st.info("No matching contacts.")
            else:
                st.error(f"Search failed: {r.status_code}")
        except Exception as e:
            st.error(f"Search error: {e}")

# === GMAIL POLL ===
if st.button("Refresh Gmail (poll now)"):
    with st.spinner("Checking inbox..."):
        try:
            r = requests.post(f"{BACKEND}/freshness/trigger", timeout=10)
            if r.status_code == 200:
                st.success("Gmail checked!")
            else:
                st.error("Failed to poll Gmail.")
        except:
            st.error("Gmail service unavailable.")