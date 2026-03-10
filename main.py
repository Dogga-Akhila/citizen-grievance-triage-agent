import streamlit as st
import os
from database import DatabaseManager
from auth import AuthenticationClass
from complaint_handler import ComplaintHandlerClass
from citizen_panel import CitizenPanelClass
from admin_panel import AdminPanelClass
from utils import Utils, LANGUAGES
import warnings

# Suppress warnings from google-generativeai
warnings.filterwarnings("ignore", category=FutureWarning)

# Page Config
st.set_page_config(
    page_title="GHMC Grievance Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Core Classes
if 'db' not in st.session_state:
    st.session_state['db'] = DatabaseManager()
if 'auth' not in st.session_state:
    st.session_state['auth'] = AuthenticationClass(st.session_state['db'])
if 'handler' not in st.session_state:
    st.session_state['handler'] = ComplaintHandlerClass(st.session_state['db'])

def main():
    # Sidebar Language Selector
    selected_lang_name = st.sidebar.selectbox("Language / भाषा / భాష", list(LANGUAGES.keys()))
    lang_code = LANGUAGES[selected_lang_name]
    
    st.sidebar.title("GHMC Portal")
    
    # Theme Selector
    theme = st.sidebar.selectbox("Theme / थिम", ["Light", "Dark"])
    
    # Dynamic CSS Variables
    if theme == "Light":
        bg_gradient = "linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)"
        sidebar_bg = "#ffffff"
        card_bg = "#ffffff"
        text_color = "#2c3e50"
        border_color = "#e0e0e0"
        shadow_color = "rgba(0,0,0,0.1)"
    else:
        bg_gradient = "linear-gradient(135deg, #0f2027 0%, #203a43 100%)"
        sidebar_bg = "#1e272e"
        card_bg = "#2c3e50"
        text_color = "#ecf0f1"
        border_color = "#4b6584"
        shadow_color = "rgba(0,0,0,0.3)"

    # Apply Global CSS
    st.markdown(f"""
    <style>
    /* Global Font & Colors */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');
    
    html, body, [class*="css"]  {{
        font-family: 'Poppins', sans-serif;
        color: {text_color};
    }}

    /* Vibrant Background & Main Container */
    .stApp {{
        background: {bg_gradient};
    }}

    /* Sidebar Styling */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
        border-right: 1px solid {border_color};
    }}
    
    [data-testid="stSidebar"] * {{
        color: {text_color} !important;
    }}

    /* Card-like Containers */
    div[data-testid="stForm"], div.stExpander {{
        background: {card_bg};
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px {shadow_color};
        border: 1px solid {border_color};
    }}
    
    /* Metric Cards */
    [data-testid="stMetric"] {{
        background-color: {card_bg};
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px {shadow_color};
        text-align: center;
        border: 1px solid {border_color};
    }}
    
    [data-testid="stMetricLabel"] {{
        color: {text_color} !important;
    }}
    
    [data-testid="stMetricValue"] {{
        color: {text_color} !important;
    }}

    /* Buttons - Modern & Interactive */
    .stButton > button {{
        background: linear-gradient(45deg, #FF6B6B, #FF8E53);
        color: white !important;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 107, 107, 0.6);
        background: linear-gradient(45deg, #FF8E53, #FF6B6B);
    }}

    /* Input Fields */
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {{
        border-radius: 10px;
        border: 2px solid {border_color};
        padding: 10px;
        background-color: {card_bg};
        color: {text_color};
    }}
    
    .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {{
        border-color: #FF6B6B;
        box-shadow: 0 0 0 1px #FF6B6B;
    }}
    
    /* Selectbox */
    div[data-baseweb="select"] > div {{
        background-color: {card_bg};
        color: {text_color};
        border-color: {border_color};
    }}

    /* Force text color on standard elements, labels, and headers */
    .stMarkdown, .stText, p, label, h1, h2, h3, h4, h5, h6, 
    div[data-testid="stMetricLabel"], div[data-testid="stMetricValue"] {{
        color: {text_color} !important;
    }}
    
    /* Specific targeting for Input/Selectbox Labels */
    div[data-testid="stTextInput"] label, div[data-testid="stSelectbox"] label, div[data-testid="stTextArea"] label {{
        color: {text_color} !important;
    }}

    /* Login Page Glassmorphism */
    h1, h2, h3, h4, h5, h6 {{
        color: {text_color} !important;
        text-align: center;
        font-weight: 700;
    }}
    
    </style>
    """, unsafe_allow_html=True)
    
    # Session State Management
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
        
    if not st.session_state['logged_in']:
        action = st.sidebar.radio("Menu", [Utils.get_translation('login', lang_code), Utils.get_translation('register', lang_code)])
        
        st.title("🏛️ Greater Hyderabad Municipal Corporation")
        st.subheader("Integrated Grievance Redressal System")
        
        if action == Utils.get_translation('login', lang_code):
            st.session_state['auth'].login_user()
        else:
            st.session_state['auth'].register_user()
            
    else:
        # Logout Button
        if st.sidebar.button(Utils.get_translation('logout', lang_code)):
            st.session_state['logged_in'] = False
            st.session_state['user'] = None
            st.rerun()
            
        user = st.session_state['user']
        role = user['role']
        
        if role == 'Citizen':
            panel = CitizenPanelClass(st.session_state['db'], st.session_state['handler'], lang_code)
            panel.render(user)
        elif role == 'Admin':
            panel = AdminPanelClass(st.session_state['db'], st.session_state['handler'], lang_code)
            panel.render()

if __name__ == "__main__":
    main()
