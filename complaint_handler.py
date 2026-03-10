import streamlit as st
import google.generativeai as genai
import os
import uuid
from database import DatabaseManager
from datetime import datetime
from PIL import Image

class ComplaintHandlerClass:
    """
    Handles creation, analysis, and management of grievances.
    """
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def analyze_complaint_ai(self, text, image_path=None):
        """
        Uses Gemini to categorize and analyze the complaint.
        """
        if not self.api_key:
            return "General", "Medium", "Analysis Unavailable (No Key)", "General Administration"

        # Try list of models if one fails
        model_names = ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-flash-latest']
        
        response = None
        used_model = None

        for m_name in model_names:
            try:
                model = genai.GenerativeModel(m_name)
                prompt = f"""
                Analyze the following grievance text (and image if provided) for a municipal corporation.
                1. Categorize it into one of these: Roads & Buildings, Sanitation, Water Supply, Electricity, Parks & Gardens, General Administration.
                2. Determine Urgency: Low, Medium, High, Critical.
                3. Provide a 1-sentence technical explanation.
                4. Suggest the Department.
                
                Return format: Category | Urgency | Explanation | Department
                
                Text: {text}
                """
                inputs = [prompt]
                if image_path:
                    # gemini-pro (text only) cannot handle images
                    if 'vision' not in m_name and 'flash' not in m_name and m_name == 'gemini-pro':
                         continue 
                    
                    try:
                        img = Image.open(image_path)
                        inputs.append(img)
                    except:
                        pass 
                
                response = model.generate_content(inputs)
                used_model = m_name
                break # Success
            except Exception:
                continue # Try next model

        if not response:
             return "Uncategorized", "Medium", "AI Analysis Failed (Check API Key/Model)", "General Administration"

        try:
            parts = response.text.split('|')
            if len(parts) >= 4:
                return parts[0].strip(), parts[1].strip(), parts[2].strip(), parts[3].strip()
            return "Uncategorized", "Medium", response.text, "General Administration"
        except Exception as e:
            st.warning(f"AI Analysis Failed: {e}")
            return "Manual Review", "Medium", "AI Error", "General Administration"

    def process_voice_complaint(self, audio_path):
        """
        Uses Gemini 1.5 Flash (Multimodal) to transcribe and translate audio directly.
        """
        if not self.api_key:
            return "API Key Missing", "API Key Missing"

        try:
            # Upload file using Gemini File API
            audio_file = genai.upload_file(path=audio_path)
            
            # Try specific model versions with fallback
            prompt = """
            Listen to this audio.
            1. Transcribe it exactly in its original language.
            2. Translate it to standard English.
            
            Return the output strictly in this format:
            Original: <transcription>
            Translation: <translation>
            """
            
            model_names = ['gemini-2.0-flash', 'gemini-2.5-flash', 'gemini-flash-latest']
            response = None
            last_error = "Unknown"
            
            for m_name in model_names:
                try:
                    print(f"Trying model for voice: {m_name}")
                    model = genai.GenerativeModel(m_name)
                    response = model.generate_content([prompt, audio_file])
                    print(f"Success with {m_name}")
                    break
                except Exception as e:
                    print(f"Failed {m_name}: {e}")
                    last_error = str(e)
                    continue
            
            if not response:
                return f"AI Error ({last_error})", "AI Error"
            
            # Basic parsing of the response
            text = response.text
            transcription = "See translation"
            translation = text
            
            if "Original:" in text and "Translation:" in text:
                parts = text.split("Translation:")
                transcription = parts[0].replace("Original:", "").strip()
                translation = parts[1].strip()
            
            return transcription, translation

        except Exception as e:
            st.error(f"Voice Processing Error: {e}")
            return None, None

    def submit_complaint(self, username, text, address, image_path, lat, long, phone):
        """
        Processes and saves a new complaint.
        """
        # AI Analysis
        category, urgency, explanation, department = self.analyze_complaint_ai(text, image_path)
        
        # Ward determination (Basic Mock Logic)
        ward = "General Ward" # In real app, poly-contains check with lat/long
        
        ticket_id = f"TICK-{uuid.uuid4().hex[:8].upper()}"
        
        query = '''
            INSERT INTO complaints (ticket_id, username, text, image_path, latitude, longitude, 
                                  ward, category, urgency, explanation, department, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        success = self.db.execute_query(query, (
            ticket_id, username, text, image_path, lat, long, 
            ward, category, urgency, explanation, department, phone
        ))
        
        return success, ticket_id

    def update_status(self, ticket_id, new_status):
        """Updates the status of a complaint."""
        query = "UPDATE complaints SET status = ? WHERE ticket_id = ?"
        return self.db.execute_query(query, (new_status, ticket_id))

    def assign_department(self, ticket_id, new_dept):
        """Updates the department of a complaint."""
        query = "UPDATE complaints SET department = ? WHERE ticket_id = ?"
        return self.db.execute_query(query, (new_dept, ticket_id))

    def describe_image(self, image_path):
        """
        Analyzes the uploaded image and returns a description of the grievance seen.
        Includes retry logic and model fallbacks for handling quotas.
        """
        if not self.api_key:
            return "Image analysis unavailable (No Key)"

        # List of models to try in order of preference (Based on available models)
        model_names = ['gemini-2.5-flash', 'gemini-2.0-flash']
        
        import time
        
        img = Image.open(image_path)
        prompt = "Identify the civic issue in this image (e.g., pothole, garbage, broken street light). Describe it in 1 sentence."

        for m_name in model_names:
            try:
                # 1. Try the model
                model = genai.GenerativeModel(m_name)
                response = model.generate_content([prompt, img])
                return response.text.strip()
                
            except Exception as e:
                # Check for rate limit error specifically if possible, or just log and continue
                error_str = str(e)
                print(f"Model {m_name} failed: {error_str}") # Log to console for debugging
                if "429" in error_str or "Resource exhausted" in error_str:
                    # Wait briefly before trying next model
                    time.sleep(2) # Increased wait time
                    continue 
                else:
                    # If it's another error (like model not found), also continue to next fallback
                    continue
        
        # If all failed
        st.error("Image Analysis failed due to high server load. Please describe manually.")
        return None

    def analyze_location_consistency(self, text, image_path, lat, long):
        """
        Uses Gemini to predict/verify location context.
        """
        if not self.api_key:
            return "AI Analysis Unavailable"
            
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            inputs = []
            inputs.append(f"""
            Analyze this grievance context and current coordinates ({lat}, {long}).
            1. Does the description mention a specific location (landmarks, street names)?
            2. If yes, compare it generally with the provided coordinates (are they plausibly within India?).
            3. If an image is provided, does it contain visual landmarks or street signs?
            
            Grievance: {text}
            
            Return a short paragraph assessing if the location data seems consistent or identifying any named locations found in text/image. Do NOT flag it as inconsistent just because it is not in Hyderabad.
            """)
            
            if image_path and image_path != 'None':
                try:
                    img = Image.open(image_path)
                    inputs.append(img)
                except:
                    pass
            
            response = model.generate_content(inputs)
            return response.text
        except Exception as e:
            return f"Error predicting location: {e}"
