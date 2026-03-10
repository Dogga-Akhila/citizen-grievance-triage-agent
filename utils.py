import streamlit as st
from PIL import Image
import os
import requests
from dotenv import load_dotenv

load_dotenv()

LANGUAGES = {
    'English': 'en',
    'Telugu': 'te',
    'Hindi': 'hi'
}

TRANSLATIONS = {
    'en': {
        'login': 'Login',
        'register': 'Register',
        'username': 'Username',
        'password': 'Password',
        'full_name': 'Full Name',
        'role': 'Role',
        'submit': 'Submit',
        'citizen': 'Citizen',
        'admin': 'Admin',
        'welcome': 'Welcome',
        'new_complaint': 'New Grievance',
        'my_complaints': 'My Grievances',
        'description': 'Description',
        'location': 'Location',
        'upload_photo': 'Upload Photo',
        'submit_grievance': 'Submit Grievance',
        'dashboard': 'Dashboard',
        'status': 'Status',
        'logout': 'Logout'
    },
    'te': {
        'login': 'లాగిన్',
        'register': 'నమోదు',
        'username': 'వినియోగదారు పేరు',
        'password': 'పాస్‌వర్డ్',
        'full_name': 'పూర్తి పేరు',
        'role': 'పాత్ర',
        'submit': 'సమర్పించండి',
        'citizen': 'పౌరుడు',
        'admin': 'అడ్మిన్',
        'welcome': 'స్వాగతం',
        'new_complaint': 'కొత్త ఫిర్యాదు',
        'my_complaints': 'నా ఫిర్యాదులు',
        'description': 'వివరణ',
        'location': 'స్థానం',
        'upload_photo': 'ఫోటో అప్‌లోడ్ చేయండి',
        'submit_grievance': 'ఫిర్యాదు సమర్పించండి',
        'dashboard': 'డాష్‌బోర్డ్',
        'status': 'స్థితి',
        'logout': 'లాగౌట్'
    },
    'hi': {
        'login': 'लॉग इन',
        'register': 'पंजीकरण',
        'username': 'उपयोगकर्ता नाम',
        'password': 'पासवर्ड',
        'full_name': 'पूरा नाम',
        'role': 'भूमिका',
        'submit': 'जमा करें',
        'citizen': 'नागरिक',
        'admin': 'व्यवस्थापक',
        'welcome': 'स्वागत है',
        'new_complaint': 'नई शिकायत',
        'my_complaints': 'मेरी शिकायतें',
        'description': 'विवरण',
        'location': 'स्थान',
        'upload_photo': 'फोटो अपलोड करें',
        'submit_grievance': 'शिकायत दर्ज करें',
        'dashboard': 'डैशबोर्ड',
        'status': 'स्थिति',
        'logout': 'लॉग आउट'
    }
}

class Utils:
    @staticmethod
    def get_translation(key, lang_code='en'):
        """Retrieves translation for a key."""
        return TRANSLATIONS.get(lang_code, {}).get(key, key)

    @staticmethod
    def translate_text(text, target_lang):
        """
        Translates text using Google Gemini (as a robust AI Translator replacing Bhashini API).
        """
        import google.generativeai as genai
        
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
             return f"[{target_lang}] {text} (Key Missing)"

        if target_lang == 'en':
            return text 
            
        try:
            genai.configure(api_key=api_key)
            # Use Flash for speed
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            prompt = f"""
            Translate the following text to {target_lang}. 
            Only return the translated text, nothing else.
            
            Text: {text}
            """
            
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            return f"[{target_lang}] Translation Error: {e}"

    @staticmethod
    def save_uploaded_file(uploaded_file):
        """Saves uploaded file to disk."""
        if uploaded_file is None:
            return None
        
        if not os.path.exists("uploads"):
            os.makedirs("uploads")
            
        file_path = os.path.join("uploads", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return file_path
