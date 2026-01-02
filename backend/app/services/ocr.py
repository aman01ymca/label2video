from fastapi import UploadFile

async def extract_text_from_image(file: UploadFile) -> str:
    """
    Simulates OCR extraction. 
    In the future, integrate Tesseract or Google Cloud Vision here.
    """
    # Simulate processing time
    # import asyncio
    # await asyncio.sleep(1)
    
    # Return a realistic dummy string for now, varying slightly by filename length to mimic randomness if needed
    # Or just returning a standard complex list for demo purposes.
    
    return """
    Ingredients: Water, Pea Protein, Expeller-Pressed Canola Oil, Refined Coconut Oil, Rice Protein, Natural Flavors, Cocoa Butter, Mung Bean Protein, Methylcellulose, Potato Starch, Apple Extract, Pomegranate Extract, Salt, Potassium Chloride, Vinegar, Lemon Juice Concentrate, Sunflower Lecithin, Beet Juice Extract.
    Contains: Tree Nuts (Coconut).
    """
