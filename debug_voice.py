import os
from database import DatabaseManager
from complaint_handler import ComplaintHandlerClass
from dotenv import load_dotenv

load_dotenv()

# Initialize
db = DatabaseManager()
handler = ComplaintHandlerClass(db)

# File to test
audio_file = "temp_audio_Telangana.wav"

if not os.path.exists(audio_file):
    print(f"File {audio_file} not found!")
    # Create a dummy file if needed? No, let's assume it exists or use a known one.
else:
    print(f"Testing voice processing with {audio_file}...")
    transcription, translation = handler.process_voice_complaint(audio_file)
    print(f"Transcription: {transcription}")
    print(f"Translation: {translation}")
