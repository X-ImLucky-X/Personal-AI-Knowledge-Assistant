import streamlit as st
import requests
import os

# Backend API URL
BACKEND_URL = "http://127.0.0.1:8001"

if "kb_ready" not in st.session_state:
    st.session_state.kb_ready = False
if "kb_message" not in st.session_state:
    st.session_state.kb_message = None
if "kb_error" not in st.session_state:
    st.session_state.kb_error = None
if "kb_files_key" not in st.session_state:
    st.session_state.kb_files_key = None
if "kb_stats" not in st.session_state:
    st.session_state.kb_stats = None

st.set_page_config(
    page_title="Knowledge Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern UI
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #262730;
        border-right: 1px solid #41444e;
    }
    
    /* Chat Container */
    .stChatMessage {
        background-color: #1a1c24;
        border-radius: 15px;
        padding: 10px;
        margin-bottom: 15px;
        border: 1px solid #41444e;
    }
    
    /* Input Field */
    .stTextInput > div > div > input {
        background-color: #262730;
        color: #ffffff;
        border-radius: 10px;
        border: 1px solid #41444e;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 20px;
        background: linear-gradient(45deg, #2b5876, #4e4376);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }
    
    /* Header */
    h1 {
        background: -webkit-linear-gradient(45deg, #00d2ff, #3a7bd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
    
</style>
""", unsafe_allow_html=True)

# Application Header
col1, col2 = st.columns([1, 6])
with col1:
    st.markdown("# 🧠")
with col2:
    st.title("Knowledge Assistant")
    st.caption("Powered by **Llama 3** & **RAG** Technology")

# Sidebar for File Upload
with st.sidebar:
    st.subheader("📁 Knowledge Base")
    uploaded_files = st.file_uploader("Upload PDFs to chat with", type="pdf", accept_multiple_files=True)

    current_files_key = None
    if uploaded_files:
        current_files_key = tuple((f.name, getattr(f, "size", None)) for f in uploaded_files)
    if current_files_key != st.session_state.kb_files_key:
        st.session_state.kb_files_key = current_files_key
        st.session_state.kb_ready = False
        st.session_state.kb_message = None
        st.session_state.kb_error = None
        st.session_state.kb_stats = None
    
    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} files.")
        if st.button("Initialize Knowledge Base", use_container_width=True):
            with st.spinner("Processing documents... this may take a moment."):
                # Prepare multiple files for the request
                files = [("files", (file.name, file, "application/pdf")) for file in uploaded_files]
                try:
                    response = requests.post(f"{BACKEND_URL}/upload", files=files)
                    if response.status_code == 200:
                        st.session_state.kb_ready = True
                        st.session_state.kb_message = response.json().get("message")
                        st.session_state.kb_error = None
                        try:
                            status = requests.get(f"{BACKEND_URL}/kb_status").json()
                            st.session_state.kb_stats = status.get("stats")
                        except Exception:
                            st.session_state.kb_stats = None
                        st.success(f"✅ {st.session_state.kb_message}")
                        st.balloons()
                    else:
                        st.session_state.kb_ready = False
                        st.session_state.kb_message = None
                        st.session_state.kb_error = response.json().get("detail", "Unknown error")
                        st.error(f"❌ Error: {st.session_state.kb_error}")
                except Exception as e:
                    st.session_state.kb_ready = False
                    st.session_state.kb_message = None
                    st.session_state.kb_error = str(e)
                    st.error(f"⚠️ Connection error: {st.session_state.kb_error}")

    if st.session_state.kb_ready and st.session_state.kb_message:
        st.success(f"✅ Initialized: {st.session_state.kb_message}")
        if st.session_state.kb_stats:
            st.caption(
                f"Chunks: {st.session_state.kb_stats.get('chunks')} | "
                f"Chars: {st.session_state.kb_stats.get('total_chars')}"
            )
    elif st.session_state.kb_error:
        st.error(f"❌ Not initialized: {st.session_state.kb_error}")
    
    st.divider()
    st.markdown("### ℹ️ How it works")
    st.info(
        "1. Upload one or more PDF documents.\n"
        "2. Click 'Initialize'.\n"
        "3. Ask questions in the chat! The AI will answer from all documents collectively."
    )

# Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! Upload one or more documents and ask me anything about them."}
    ]

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if not st.session_state.kb_ready:
    st.info("Upload PDF(s) and click 'Initialize Knowledge Base' to start chatting.")
    prompt = None
else:
    prompt = st.chat_input("Type your question here...")

if prompt:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get bot response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("Thinking...")
        try:
            response = requests.post(f"{BACKEND_URL}/query", json={"question": prompt})
            if response.status_code == 200:
                answer = response.json().get("answer", "No answer received.")
            else:
                answer = f"Error: {response.json().get('detail', 'Unknown error')}"
        except Exception as e:
            answer = f"Connection error: {str(e)}"
        
        message_placeholder.markdown(answer)
    
    # Add assistant message to history
    st.session_state.messages.append({"role": "assistant", "content": answer})
