import os
import fitz  # PyMuPDF
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ Google API key not found. Please check your .env file.")
    st.stop()

genai.configure(api_key=api_key)

# -------------------------------
# Streamlit UI
# -------------------------------
st.title("📄 PDF Text Extraction using Gemini API")

uploaded_pdf = st.file_uploader("Upload your PDF file", type=["pdf"])

if uploaded_pdf:
    # Save uploaded file temporarily
    pdf_path = f"temp_{uploaded_pdf.name}"
    with open(pdf_path, "wb") as f:
        f.write(uploaded_pdf.read())

    # Extract text using PyMuPDF
    pdf_doc = fitz.open(pdf_path)
    extracted_text = ""
    for page in pdf_doc:
        extracted_text += page.get_text("text")

    pdf_doc.close()

    st.subheader("📑 Extracted Text Preview:")
    st.text_area("Extracted text", extracted_text[:3000], height=300)

    # Option for user
    task = st.selectbox(
        "Choose what you want Gemini to do:",
        ["Summarize Text", "Extract Key Points", "Generate Questions", "Custom Query"]
    )

    if task == "Custom Query":
        user_query = st.text_input("Ask a question about the PDF content:")

    if st.button("Process with Gemini"):
        model = genai.GenerativeModel("gemini-1.5-flash")

        if task == "Summarize Text":
            prompt = f"Summarize the following text:\n\n{extracted_text}"
        elif task == "Extract Key Points":
            prompt = f"Extract the main points from the following text:\n\n{extracted_text}"
        elif task == "Generate Questions":
            prompt = f"Generate 5 comprehension questions from the following text:\n\n{extracted_text}"
        else:
            prompt = f"Answer the question based on this text:\n\n{extracted_text}\n\nQuestion: {user_query}"

        with st.spinner("Processing with Gemini..."):
            response = model.generate_content(prompt)

        st.subheader("🤖 Gemini Output:")
        st.write(response.text)

        os.remove(pdf_path)
