import re

def clean_text(text: str) -> str:
    """Basic text cleanup."""
    # Remove multiple spaces/newlines
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def parse_ingredients(text: str) -> list[str]:
    """
    Parses a raw ingredient string into a list of individual ingredients.
    Handles parentheticals, 'Contains', and percentages.
    """
    # 1. Normalize
    clean = clean_text(text)
    
    # 2. Remove "Ingredients:" prefix if present
    # Case insensitive match for "Ingredients:" or "Ingredients" at start
    clean = re.sub(r'^ingredients[:\s]*', '', clean, flags=re.IGNORECASE)
    
    # 3. Remove "Contains: ..." at the end (simplification)
    if "Contains:" in clean:
        clean = clean.split("Contains:")[0]
        
    # 4. Split by comma, BUT ignore commas inside parentheses
    # Regex explanation: Match comma only if not followed by a closing paren without an opening one
    # This is complex with regex, so we'll use a simpler state-machine approach for robustness
    
    ingredients = []
    current = ""
    depth = 0
    
    for char in clean:
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
        
        if char == ',' and depth == 0:
            if current.strip():
                ingredients.append(current.strip())
            current = ""
        else:
            current += char
            
    if current.strip():
        ingredients.append(current.strip())
        
    return ingredients

def get_top_5(ingredients: list[str]) -> list[str]:
    """Returns the top 5 ingredients, cleaning up any parentheticals for the summary."""
    cleaned = []
    for ing in ingredients[:5]:
        # Remove anything in parentheses for the summary view
        base = re.sub(r'\(.*?\)', '', ing).strip()
        cleaned.append(base)
    return cleaned
