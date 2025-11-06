import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key from .env
API_KEY = os.getenv("GEMINI_API_KEY")

st.set_page_config(page_title="AI Interview Question Generator", layout="centered")
st.title("🧠 AI Interview Question Generator")
st.write("Generate smart interview questions using Google's Gemini AI model.")

# Check API key
if not API_KEY:
    st.error("❌ GEMINI_API_KEY not found in .env file. Please add it and restart.")
    st.stop()

# Configure Gemini
genai.configure(api_key=API_KEY)

# Choose a Gemini model (try newer 2.5 first, fallback to 1.5)
try:
    model = genai.GenerativeModel("gemini-2.5-pro")
except Exception:
    model = genai.GenerativeModel("gemini-1.5-pro")

# UI Input
topic = st.text_input("💬 Enter a topic or job role (e.g., Machine Learning, Python, Data Science):")

if st.button("🚀 Generate Questions"):
    if not topic.strip():
        st.warning("⚠️ Please enter a topic first.")
    else:
        with st.spinner("Generating interview questions..."):
            try:
                prompt = f"Generate 5 technical interview questions related to {topic}. Provide concise, clear questions only."
                response = model.generate_content(prompt)
                st.success("✅ Questions Generated!")
                st.write("### 📋 Interview Questions:")
                st.write(response.text)
            except Exception as e:
                st.error(f"⚠️ Error: {e}")

