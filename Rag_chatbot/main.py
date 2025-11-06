import os
import torch
import faiss
import numpy as np
import pickle
import streamlit as st
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
from dotenv import load_dotenv

# =====================================
# ✅ 1. Environment Setup
# =====================================
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found in .env file.")
    st.stop()

genai.configure(api_key=api_key)

# =====================================
# ✅ 2. Safe SentenceTransformer Loading
# =====================================
@st.cache_resource
def load_embedding_model(model_name: str = "all-MiniLM-L6-v2"):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    with st.spinner(f"Loading model '{model_name}' on {device}..."):
        model = SentenceTransformer(model_name, device='cpu')
        if device == "cuda":
            model.to(device)
    return model

embed_model = load_embedding_model()

# =====================================
# ✅ 3. Knowledge Base Loading / Creation
# =====================================
KB_PATH = "knowledge_base.pkl"
FAISS_PATH = "faiss_index.index"

if os.path.exists(KB_PATH) and os.path.exists(FAISS_PATH):
    with open(KB_PATH, "rb") as f:
        knowledge_base = pickle.load(f)
    faiss_index = faiss.read_index(FAISS_PATH)
else:
    documents = [
        "Retrieval-Augmented Generation (RAG) combines information retrieval and generative AI.",
        "Sentence Transformers are used to convert text into dense vector embeddings.",
        "FAISS is a library developed by Facebook AI for efficient similarity search.",
        "Gemini is a multimodal generative AI model developed by Google DeepMind.",
    ]
    embeddings = embed_model.encode(documents)
    dim = embeddings.shape[1]
    faiss_index = faiss.IndexFlatL2(dim)
    faiss_index.add(np.array(embeddings, dtype="float32"))

    with open(KB_PATH, "wb") as f:
        pickle.dump(documents, f)
    faiss.write_index(faiss_index, FAISS_PATH)
    knowledge_base = documents

# =====================================
# ✅ 4. Context Retrieval Function
# =====================================
def retrieve_context(query, top_k=2):
    query_embedding = embed_model.encode([query])
    D, I = faiss_index.search(np.array(query_embedding, dtype="float32"), top_k)
    context_docs = [knowledge_base[i] for i in I[0]]
    return "\n".join(context_docs)

# =====================================
# ✅ 5. Gemini Answer Generator
# =====================================
def generate_answer(query, context):
    prompt = f"""
You are an intelligent AI assistant.
Use the following context to answer clearly and concisely.

Context:
{context}

Question:
{query}
"""
    try:
        # ✅ Updated Gemini model name
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"⚠️ Error generating answer: {e}"

# =====================================
# ✅ 6. Streamlit App UI
# =====================================
st.set_page_config(page_title="💬 RAG Chatbot", page_icon="🤖")
st.title("🤖 Retrieval-Augmented Generation (RAG) Chatbot")

user_query = st.text_input("🧠 Ask a question:")

if user_query:
    with st.spinner("🔎 Retrieving relevant context..."):
        context = retrieve_context(user_query)

    with st.spinner("💬 Generating answer using Gemini..."):
        answer = generate_answer(user_query, context)

    st.markdown("### 🤖 Answer")
    st.write(answer)

    with st.expander("📚 Retrieved Context"):
        st.write(context)
