from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import os

app = FastAPI(title="Label2Video API")

# Mount Static Files
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Templates
templates = Jinja2Templates(directory="backend/templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

from fastapi import UploadFile, Form
from pydantic import BaseModel
from typing import List

# Services
from backend.app.services.ocr import extract_text_from_image
from backend.app.services.parser import parse_ingredients, get_top_5
from backend.app.services.audio import generate_voiceover
from backend.app.services.video import VideoComposer

class VideoRequest(BaseModel):
    productName: str
    ingredients: str

@app.post("/api/extract-text")
async def extract_text(file: UploadFile):
    text = await extract_text_from_image(file)
    return {"status": "success", "text": text}

@app.post("/api/generate-video")
async def generate_video(request: VideoRequest):
    # 1. Parse Ingredients
    ingredients_list = parse_ingredients(request.ingredients)
    top_5 = get_top_5(ingredients_list)
    
    # 2. Generate Audio per ingredient
    # For better video flow, we will chunk ingredients or read one by one.
    # Reading one by one gives best effect.
    ingredient_segments = []
    
    # Intro
    # intro_audio = generate_voiceover(f"Ingredients for {request.productName}")
    
    # Ingredients
    for ing in ingredients_list[:10]: # Limit to 10 for speed in demo
        audio_path = generate_voiceover(ing)
        if audio_path:
            ingredient_segments.append((ing, audio_path))
            
    # Top 5 Outro
    top_5_text = ", ".join(top_5)
    outro_audio = generate_voiceover(f"The top 5 ingredients are: {top_5_text}")
    
    # 3. Generate Video
    composer = VideoComposer()
    video_url = composer.generate(
        product_name=request.productName,
        ingredient_segments=ingredient_segments,
        top_5_text=top_5,
        top_5_audio=outro_audio
    )
    
    return {"status": "success", "video_url": video_url}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
