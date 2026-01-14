import sys
from pathlib import Path
import streamlit as st

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from pipeline.chatbot.detector import ChatDetector

# Page Config
st.set_page_config(page_title="Internal HR Assistant", page_icon="🏢", layout="centered")

# --- Optimized CSS for Dark Mode & Chatbot Style ---
st.markdown("""
    <style>
    /* Force main background and text visibility */
    .stApp {
        background-color: #f0f2f6;
    }

    /* Input Area: Forced Black Text */
    .stTextArea textarea {
        color: #000000 !important;
        caret-color: #000000;
        background-color: #ffffff !important;
        border-radius: 15px;
        border: 1px solid #d1d1d1;
    }

    /* Chat-like Result Box */
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 15px;
        margin-top: 20px;
    }

    .bubble {
        padding: 15px 20px;
        border-radius: 20px;
        max-width: 85%;
        line-height: 1.5;
        font-size: 16px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }

    .assistant-bubble {
        align-self: flex-start;
        background-color: #ffffff;
        color: #1e1e1e !important; /* Forced dark text for visibility */
        border-left: 5px solid #4CAF50;
    }

    .summary-header {
        font-weight: bold;
        color: #4CAF50;
        text-transform: uppercase;
        font-size: 12px;
        margin-bottom: 8px;
        display: block;
    }

    /* Button Styling */
    .stButton>button {
        background-color: #4CAF50;
        color: white !important;
        border-radius: 12px;
        height: 3em;
        transition: 0.3s;
    }
    
    /* Title coloring for Dark Mode */
    h1 {
        color: #1e1e1e !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏢 HR Success Assistant")
st.caption("Ask about leaves, payroll, or employee details.")

# --- Session Persistence ---
if "hr_assistant" not in st.session_state:
    st.session_state.hr_assistant = ChatDetector()

# --- Chat Interface ---
with st.container():
    with st.form(key='chat_form', clear_on_submit=False):
        user_input = st.text_area("User Message", height=100, placeholder="Enter your query...")
        submit_button = st.form_submit_button(label='Ask Assistant 🚀')

# --- Response Logic ---
if submit_button:
    if not user_input.strip():
        st.warning("Please type a message first.")
    else:
        with st.spinner('Generating summary...'):
            try:
                response_data = st.session_state.hr_assistant.chatbot(user_input)
                
                # Get the answer from your dictionary
                answer = response_data.get('answer', 'I could not find a summary for this request.')

                # Display in a clean Chatbot Summary Bubble
                st.markdown(f"""
                    <div class="chat-container">
                        <div class="bubble assistant-bubble">
                            <span class="summary-header">HR Summary Response</span>
                            {answer}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Error: {e}")

# Sidebar reset
if st.sidebar.button("Clear Chat History"):
    del st.session_state.hr_assistant
    st.rerun()