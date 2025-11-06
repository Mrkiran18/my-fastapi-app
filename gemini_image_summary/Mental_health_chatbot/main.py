import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from gtts import gTTS
from io import BytesIO

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("⚠️ Google API key not found. Please check your .env file.")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)

# -------------------------------
# Streamlit App UI
# -------------------------------
st.set_page_config(page_title="🧠 Mental Health Chatbot", page_icon="💬")
st.title("🧠 Mental Health Support Chatbot")
st.markdown("I'm here to listen and help you reflect. 💛 Share how you're feeling below.")
st.divider()

# Initialize chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# -------------------------------
# Gemini Response Function
# -------------------------------
def get_gemini_response(user_input):
    try:
        model = genai.GenerativeModel("gemini-2.5-pro")
        chat = model.start_chat(
            history=[
                {
                    "role": "user",
                    "parts": (
                        "You are a compassionate mental health assistant. "
                        "Provide gentle, understanding, and supportive responses."
                    ),
                }
            ]
        )
        response = chat.send_message(user_input)
        return response.text
    except Exception as e:
        return f"⚠️ Error: {e}"

# -------------------------------
# Chat Input
# -------------------------------
user_input = st.text_area("🗣️ How are you feeling today?", placeholder="Type your thoughts here...")

if st.button("Send 💬"):
    if user_input.strip():
        with st.spinner("Thinking with empathy... 💭"):
            bot_reply = get_gemini_response(user_input)
            st.session_state.chat_history.append(("You", user_input))
            st.session_state.chat_history.append(("Chatbot", bot_reply))
    else:
        st.warning("Please type something before sending.")

# -------------------------------
# Display Chat History
# -------------------------------
if st.session_state.chat_history:
    st.divider()
    st.subheader("💬 Conversation")
    for sender, message in st.session_state.chat_history:
        if sender == "You":
            st.markdown(f"**🧍‍♂️ You:** {message}")
        else:
            st.markdown(f"**🤖 Chatbot:** {message}")

# -------------------------------
# Text-to-Speech + Download
# -------------------------------
if st.session_state.chat_history:
    last_response = st.session_state.chat_history[-1][1]
    if st.button("🔊 Read Aloud"):
        with st.spinner("Converting chatbot response to speech... 🎧"):
            try:
                tts = gTTS(text=last_response, lang="en")
                audio_bytes = BytesIO()
                tts.write_to_fp(audio_bytes)
                audio_bytes.seek(0)

                # Play audio in Streamlit
                st.audio(audio_bytes, format="audio/mp3")

                # Download button for speech
                st.download_button(
                    label="📥 Download Chatbot Speech (MP3)",
                    data=audio_bytes,
                    file_name="chatbot_response.mp3",
                    mime="audio/mpeg",
                )
            except Exception as e:
                st.error(f"❌ Error generating speech: {e}")
