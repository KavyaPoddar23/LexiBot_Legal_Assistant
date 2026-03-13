import streamlit as st
from models.llm import get_response, get_rag_response
from utils.rag_utils import process_document, retrieve_relevant_chunks
from utils.search_utils import web_search, should_use_web_search


st.set_page_config(
    page_title="LexiBot - Legal Document Assistant",
    page_icon="⚖️",
    layout="wide"
)

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background-color: #0f1117;
        }

        .main-header {
            padding: 1.5rem 0 0.5rem 0;
            border-bottom: 1px solid #2a2d3e;
            margin-bottom: 1.5rem;
        }

        .main-title {
            font-size: 1.9rem;
            font-weight: 700;
            color: #e8e8f0;
            margin: 0;
        }

        .main-subtitle {
            font-size: 0.9rem;
            color: #8b8fa8;
            margin-top: 0.3rem;
        }

        .status-bar {
            background-color: #1a1d2e;
            border: 1px solid #2a2d3e;
            border-radius: 8px;
            padding: 0.6rem 1rem;
            margin-bottom: 1.2rem;
            font-size: 0.85rem;
            color: #a0a4bd;
        }

        .status-bar.doc-mode {
            border-left: 3px solid #4f8ef7;
            color: #7eb8f7;
        }

        .status-bar.web-mode {
            border-left: 3px solid #43c59e;
            color: #43c59e;
        }

        .status-bar.chat-mode {
            border-left: 3px solid #7c6af7;
            color: #a89cf7;
        }

        section[data-testid="stSidebar"] {
            background-color: #13151f;
            border-right: 1px solid #1e2130;
        }

        section[data-testid="stSidebar"] .stMarkdown p {
            color: #c8cad8;
        }

        .sidebar-logo {
            font-size: 1.4rem;
            font-weight: 700;
            color: #e8e8f0;
            letter-spacing: 0.5px;
        }

        .sidebar-tagline {
            font-size: 0.78rem;
            color: #6b6f86;
            margin-top: -0.3rem;
        }

        .sidebar-section-title {
            font-size: 0.75rem;
            font-weight: 600;
            color: #6b6f86;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.5rem;
        }

        .stRadio label {
            color: #c8cad8 !important;
            font-size: 0.88rem;
        }

        .stRadio div[role="radiogroup"] {
            gap: 0.4rem;
        }

        .stFileUploader label {
            color: #c8cad8 !important;
        }

        .stButton > button {
            background-color: #1e2130;
            color: #c8cad8;
            border: 1px solid #2a2d3e;
            border-radius: 6px;
            font-size: 0.85rem;
            padding: 0.4rem 1rem;
            width: 100%;
            transition: all 0.2s;
        }

        .stButton > button:hover {
            background-color: #2a2d3e;
            border-color: #4f8ef7;
            color: #e8e8f0;
        }

        .stChatMessage {
            background-color: #1a1d2e !important;
            border: 1px solid #2a2d3e !important;
            border-radius: 10px !important;
            padding: 0.8rem !important;
            margin-bottom: 0.8rem !important;
        }

        .stChatMessage p {
            color: #d4d6e4 !important;
            font-size: 0.92rem;
            line-height: 1.6;
        }

        .stChatInputContainer {
            background-color: #13151f !important;
            border-top: 1px solid #1e2130 !important;
            padding-top: 0.8rem;
        }

        .stTextInput input, .stChatInput textarea {
            background-color: #1a1d2e !important;
            color: #e8e8f0 !important;
            border: 1px solid #2a2d3e !important;
            border-radius: 8px !important;
        }

        .stAlert {
            border-radius: 8px;
            font-size: 0.85rem;
        }

        .stDivider {
            border-color: #1e2130 !important;
        }

        .how-to-use {
            background-color: #1a1d2e;
            border-radius: 8px;
            padding: 0.8rem 1rem;
            font-size: 0.82rem;
            color: #8b8fa8;
            line-height: 1.8;
        }

        .how-to-use span {
            color: #7eb8f7;
            font-weight: 600;
        }
    </style>
""", unsafe_allow_html=True)


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vector_index" not in st.session_state:
    st.session_state.vector_index = None
if "doc_chunks" not in st.session_state:
    st.session_state.doc_chunks = None
if "doc_loaded" not in st.session_state:
    st.session_state.doc_loaded = False
if "remove_doc" not in st.session_state:
    st.session_state.remove_doc = False


if st.session_state.remove_doc:
    st.session_state.vector_index = None
    st.session_state.doc_chunks = None
    st.session_state.doc_loaded = False
    st.session_state.remove_doc = False


with st.sidebar:
    st.markdown('<div class="sidebar-logo">⚖️ LexiBot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-tagline">Legal Document Assistant</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="sidebar-section-title">📄 Document</div>', unsafe_allow_html=True)

    if not st.session_state.doc_loaded:
        uploaded_file = st.file_uploader(
            "Upload a legal PDF",
            type=["pdf"],
            help="Upload contracts, agreements, or any legal PDF"
        )

        if uploaded_file is not None:
            with st.spinner("Reading document..."):
                try:
                    uploaded_file.seek(0)
                    index, chunks, error = process_document(uploaded_file)
                    if error:
                        st.error(f"{error}")
                    else:
                        st.session_state.vector_index = index
                        st.session_state.doc_chunks = chunks
                        st.session_state.doc_loaded = True
                        st.rerun()
                except Exception as e:
                    st.error(f"Upload error: {str(e)}")
    else:
        st.success(f"✓ Document ready — {len(st.session_state.doc_chunks)} sections indexed")
        if st.button("✕ Remove Document"):
            st.session_state.remove_doc = True
            st.rerun()

    st.divider()

    st.markdown('<div class="sidebar-section-title">⚙️ Settings</div>', unsafe_allow_html=True)

    response_mode = st.radio(
        "Response Mode",
        options=["concise", "detailed"],
        index=0,
        help="Concise = short answers. Detailed = in-depth explanation."
    )

    st.markdown("")
    enable_web_search = st.toggle(
        "🌐 Enable Web Search",
        value=False,
        help="Search the web for recent or live legal information"
    )

    st.divider()

    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    st.markdown("""
        <div class="how-to-use">
            <span>① </span> Upload a legal PDF<br>
            <span>② </span> Ask questions about it<br>
            <span>③ </span> Enable web search for live info<br>
            <span>④ </span> Switch concise / detailed mode
        </div>
    """, unsafe_allow_html=True)


st.markdown('<div class="main-header"><div class="main-title">⚖️ LexiBot</div><div class="main-subtitle">Ask questions about your legal documents, or get real-time legal information from the web.</div></div>', unsafe_allow_html=True)

if st.session_state.doc_loaded and not enable_web_search:
    st.markdown('<div class="status-bar doc-mode">📄 Document mode — questions are answered from your uploaded document</div>', unsafe_allow_html=True)
elif st.session_state.doc_loaded and enable_web_search:
    st.markdown('<div class="status-bar web-mode">🌐 Web search + Document mode — web search takes priority for live queries</div>', unsafe_allow_html=True)
elif enable_web_search:
    st.markdown('<div class="status-bar web-mode">🌐 Web search enabled — live information will be fetched when needed</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="status-bar chat-mode">💬 General chat mode — upload a document or enable web search for more features</div>', unsafe_allow_html=True)


for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


user_input = st.chat_input("Ask me anything about your legal document...")

if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                if enable_web_search and should_use_web_search(user_input):
                    search_results = web_search(user_input)
                    context = f"Web search results:\n{search_results}"
                    response = get_rag_response(user_input, context, mode=response_mode)
                    response = f"🌐 *From web search:*\n\n{response}"

                elif st.session_state.doc_loaded and st.session_state.vector_index is not None:
                    relevant_chunks = retrieve_relevant_chunks(
                        user_input,
                        st.session_state.vector_index,
                        st.session_state.doc_chunks
                    )
                    context = "\n\n".join(relevant_chunks)
                    response = get_rag_response(user_input, context, mode=response_mode)
                    response = f"📄 *From your document:*\n\n{response}"

                else:
                    messages = [{"role": m["role"], "content": m["content"]}
                                for m in st.session_state.chat_history[:-1]]
                    messages.append({"role": "user", "content": user_input})
                    response = get_response(messages, mode=response_mode)

            except Exception as e:
                response = f"Something went wrong: {str(e)}"

        st.markdown(response)

    st.session_state.chat_history.append({"role": "assistant", "content": response})