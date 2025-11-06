import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found in .env file.")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)

# Streamlit App
st.set_page_config(page_title="Gemini Email Rewriter ✉️", page_icon="📧", layout="centered")
st.title("📧 Gemini Email Rewriter")
st.markdown("Make your emails sound **more polite, formal, or professional** instantly.")

email_text = st.text_area("✍️ Paste your email here:", height=200)
tone = st.selectbox("🎯 Choose tone:", ["Professional", "Polite", "Friendly", "Concise"])

if st.button("✨ Rewrite Email"):
    if not email_text.strip():
        st.warning("Please enter an email to rewrite.")
    else:
        with st.spinner("Rewriting your email..."):
            try:
                model = genai.GenerativeModel("gemini-2.5-flash")
                prompt = f"Rewrite the following email in a {tone.lower()} tone. Keep the meaning same.\n\nEmail:\n{email_text}"
                response = model.generate_content(prompt)
                st.success("✅ Rewritten Email:")
                st.write(response.text)
            except Exception as e:
                st.error(f"Error: {e}")
