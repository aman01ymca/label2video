import os
from gtts import gTTS
import uuid

AUDIO_DIR = "backend/static/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

def generate_voiceover(text: str) -> str:
    """
    Generates a voiceover for the given text using gTTS.
    Returns the relative path to the generated audio file.
    """
    try:
        if not text.strip():
            return ""
            
        # Create unique filename
        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(AUDIO_DIR, filename)
        
        # Generate
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(filepath)
        
        return f"/static/audio/{filename}"
    except Exception as e:
        print(f"TTS Error: {e}")
        return ""
