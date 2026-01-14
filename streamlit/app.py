import sys
from pathlib import Path

# Add the project root directory to Python path using pathlib
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

import streamlit as st
from pipeline.chatbot.detector import ChatDetector


@st.cache_resource
def load_detector():
    return ChatDetector()

detector = load_detector()

# Page Configuration
st.set_page_config(
    page_title="AI Detector Interface",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for a beautiful UI
st.markdown("""
    <style>
    /* Main container styling */
    .main {
        background-color: #f5f7f9;
    }
    
    /* Title styling */
    h1 {
        color: #1E1E1E;
        font-family: 'Helvetica Neue', sans-serif;
        text-align: center;
        margin-bottom: 2rem;
    }

    /* Input area styling */
    .stTextArea textarea {
        background-color: #ffffff;
        color: #000000;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        padding: 15px;
        font-size: 16px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        caret-color: #000000;
    }
    
    /* Optional: Change text color when typing (placeholder vs input) */
    .stTextArea textarea::placeholder {
        color: #888;
    }
    
    /* Button styling */
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
        transform: translateY(-2px);
    }

    /* Result container styling */
    .result-box {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2196F3;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-top: 20px;
    }
    .result-label {
        font-size: 14px;
        color: #888;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .result-content {
        font-size: 18px;
        color: #333;
        font-family: 'Courier New', monospace;
    }
    </style>
""", unsafe_allow_html=True)

# --- Main Interface ---

st.title("🤖 AI Detection Hub")

st.markdown("Enter your query below to analyze it with the detector model.")

# Using a form ensures the script doesn't rerun on every keystroke, only on submit
with st.form(key='query_form'):
    user_input = st.text_area("Input Text", height=150, placeholder="Type your query here...")
    
    # Create two columns for layout alignment (button on the right)
    col1, col2 = st.columns([3, 1])
    with col2:
        submit_button = st.form_submit_button(label='Analyze Query 🚀')

# --- Logic Section ---
if submit_button:
    if user_input.strip() == "":
        st.warning("⚠️ Please enter some text before analyzing.")
    else:
        with st.spinner('Running detection model...'):
            try:
                # Call your actual function here
                result = detector.chatbot(user_input)
                
                # Display Result using Custom HTML for the "Label" look
                st.markdown(f"""
                    <div class="result-box">
                        <div class="result-label">Detector Output</div>
                        <div class="result-content">{result}</div>
                    </div>
                """, unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"An error occurred: {e}")