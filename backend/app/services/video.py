import os
import random
from moviepy.editor import ImageClip, TextClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips, concatenate_audioclips
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = "backend/assets"
OUTPUT_DIR = "backend/static/videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Font setup - try to find a system font or use default
FONT = "Arial-Bold" if os.name == 'nt' else "DejaVuSans-Bold"

def generate_video_file(product_name: str, ingredients: list[str], top_5: list[str], audio_path: str) -> str:
    """
    Generates a vertical video (1080x1920) displaying the product and ingredients.
    This implementation is simplified to:
    1. Static background (hand holding bottle).
    2. Product Name Overlay.
    3. Ingredient scrolling/switching text synced approx 
       (Since we only have one full audio file if generated in bulk, 
        or better: we generate audio per ingredient to sync perfectly).
    
    Refined Approach:
    - We need PER-INGREDIENT audio to sync text.
    - So this function will coordinate with audio.py to generate clips.
    """
    pass # Replaced by the robust class below

class VideoComposer:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.bg_image_path = os.path.join(ASSETS_DIR, "hand_holding_bottle.png") # Generated Asset
        self.font = FONT

    def create_text_image(self, text: str, fontsize: int = 70, color: str = 'white', size: tuple = (900, None)) -> str:
        """Generates a text image using PIL and saves it temporarily."""
        # Create a dummy image to calculate text size
        # This is a simplified text wrapper for the demo
        width = size[0]
        
        # Estimate height lines
        # Simple wrapping
        words = text.split()
        lines = []
        current_line = []
        
        # Load font
        try:
            pil_font = ImageFont.truetype(self.font + ".ttf", fontsize)
        except:
            try:
                pil_font = ImageFont.truetype("arial.ttf", fontsize)
            except:
                pil_font = ImageFont.load_default()

        # Wrap text
        for word in words:
            current_line.append(word)
            # basic check
            if len(" ".join(current_line)) * (fontsize/2) > width:
                current_line.pop()
                lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            lines.append(" ".join(current_line))
            
        text_height = len(lines) * (fontsize + 10) + 50
        img = Image.new('RGBA', (width, text_height), (0,0,0,0))
        draw = ImageDraw.Draw(img)
        
        y = 10
        for line in lines:
            # draw.text is simple
            # Outline
            draw.text((10-2, y), line, font=pil_font, fill='black')
            draw.text((10+2, y), line, font=pil_font, fill='black')
            draw.text((10, y-2), line, font=pil_font, fill='black')
            draw.text((10, y+2), line, font=pil_font, fill='black')
            
            # Text
            draw.text((10, y), line, font=pil_font, fill=color)
            y += fontsize + 10
            
        temp_path = os.path.join(ASSETS_DIR, f"temp_text_{random.randint(0,100000)}.png")
        img.save(temp_path)
        return temp_path

    def create_clip(self, text: str, audio_file: str) -> CompositeVideoClip:
        """Creates a single video segment for one ingredient/line."""
        
        # Audio
        audio = AudioFileClip(audio_file)
        duration = audio.duration + 0.2
        
        # Background
        if os.path.exists(self.bg_image_path):
             bg = ImageClip(self.bg_image_path).set_duration(duration).resize(height=1920).crop(x1=0, y1=0, width=1080, height=1920, x_center=self.width/2, y_center=self.height/2)
        else:
             bg = ImageClip(Image.new('RGB', (1080, 1920), 'black').save("temp_black.png") or "temp_black.png").set_duration(duration)

        # Text Overlay via PIL
        txt_img_path = self.create_text_image(text)
        txt_clip = (ImageClip(txt_img_path)
                    .set_position('center')
                    .set_duration(duration))
        
        video = CompositeVideoClip([bg, txt_clip]).set_audio(audio)
        
        # Cleanup temp file? Not in dev to keep it simple, or user os.remove
        return video

    def generate(self, product_name: str, ingredient_segments: list[tuple[str, str]], top_5_text: str, top_5_audio: str) -> str:
        """
        ingredient_segments: List of (text, audio_path)
        """
        clips = []
        
        # 1. Intro loop (Product Name) is rendered similarly or just skipped for now to focus on ingredients
        # Let's add the product name as the first clip with the first ingredient audio or silence
        
        for text, audiopath in ingredient_segments:
            clip = self.create_clip(text, audiopath)
            clips.append(clip)
            
        # 3. Outro / Top 5
        outro_audio = AudioFileClip(top_5_audio)
        outro_dur = outro_audio.duration + 1.0
        
        if os.path.exists(self.bg_image_path):
             bg = ImageClip(self.bg_image_path).set_duration(outro_dur).resize(height=1920).crop(x1=0, y1=0, width=1080, height=1920, x_center=self.width/2, y_center=self.height/2)
        else:
             bg = TextClip("", size=(1080, 1920), color='black').set_duration(outro_dur)
             
        top_5_display = "TOP 5:\n" + "\n".join([f"- {x}" for x in top_5_text])
        txt_img_path = self.create_text_image(top_5_display, fontsize=60, color='#86efac')
        
        outro_txt = (ImageClip(txt_img_path)
                    .set_position('center')
                    .set_duration(outro_dur))
        
        outro_clip = CompositeVideoClip([bg, outro_txt]).set_audio(outro_audio)
        clips.append(outro_clip)
        
        # Concat
        from moviepy.editor import concatenate_videoclips
        final_video = concatenate_videoclips(clips, method="compose")
        
        # Export
        filename = f"{random.randint(1000,9999)}_video.mp4"
        output_path = os.path.join(OUTPUT_DIR, filename)
        
        # Preset ultrafast for development speed
        final_video.write_videofile(output_path, fps=24, codec='libx264', audio_codec='aac', threads=4, preset='ultrafast')
        
        return f"/static/videos/{filename}"
