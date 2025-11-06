import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found in .env file.")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)

st.title("🎬 Video Text Extractor (Gemini 1.5)")

uploaded_file = st.file_uploader("📂 Upload a video file", type=["mp4", "mov", "avi", "mkv"])

if uploaded_file:
    st.video(uploaded_file)
    st.success(f"✅ Uploaded: {uploaded_file.name}")

    if st.button("Extract text"):
        with st.spinner("⏳ Extracting text from video..."):
            try:
                # Save video temporarily
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                # Upload video to Gemini
                uploaded_video = genai.upload_file(temp_path)

                # Use latest model
                model = genai.GenerativeModel("models/gemini-1.5-flash")

                # Generate content
                prompt = "Extract all visible and spoken text from this video accurately."
                response = model.generate_content([uploaded_video, prompt])

                st.subheader("📝 Extracted Text:")
                st.write(response.text)

                # Cleanup
                os.remove(temp_path)

            except Exception as e:
                st.error(f"❌ Error: {e}")

else:
    st.info("👆 Please upload a video file to start.")
