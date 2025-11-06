import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Get API key from environment
api_key = os.getenv("GOOGLE_API_KEY")

# Check if key loaded properly
if not api_key:
    st.error("❌ GOOGLE_API_KEY not found. Please check your .env file.")
else:
    genai.configure(api_key=api_key)

# Initialize Gemini model

model = genai.GenerativeModel("gemini-1.5-pro-latest")



# Streamlit UI setup
st.set_page_config(page_title="💬 Gemini AI Chatbot", layout="centered")
st.title("💬 Gemini AI Chatbot")
st.write("Ask me anything — powered by Google's Gemini model.")

# Input box
user_input = st.text_input("You:", placeholder="Type your question here...")

# Generate response
if st.button("Send"):
    if user_input.strip() == "":
        st.warning("Please enter a question.")
    else:
        try:
            response = model.generate_content(user_input)
            st.success(response.text)
        except Exception as e:
            st.error(f"Error: {e}")
