"""
FastAPI backend for the recipe chatbot.
Provides REST API endpoints for the chatbot functionality.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import os
import logging
from pathlib import Path

from model_handler import get_model_handler, initialize_model
from lightweight_model import get_lightweight_model

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Recipe Chatbot API",
    description="AI-powered recipe recommendation chatbot",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    recipe: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None

class RecipeRequest(BaseModel):
    ingredients: List[str]

class RecipeResponse(BaseModel):
    recipe: Optional[Dict[str, Any]]
    suggestions: List[Dict[str, Any]]

# Global variables
model_initialized = False
use_lightweight = False

@app.on_event("startup")
async def startup_event():
    """Initialize the model on startup."""
    global model_initialized, use_lightweight
    logger.info("Initializing recipe chatbot model...")
    
    # Force lightweight mode for better performance and reliability
    logger.info("Using lightweight model for better performance")
    use_lightweight = True
    model_initialized = True
    
    # Initialize lightweight model
    try:
        lightweight_model = get_lightweight_model()
        logger.info("Lightweight model initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing lightweight model: {e}")
        model_initialized = False

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main chatbot interface."""
    try:
        frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
        if frontend_path.exists():
            return FileResponse(frontend_path)
        else:
            return HTMLResponse("""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Recipe Chatbot</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; }
                    .container { max-width: 800px; margin: 0 auto; }
                    .error { color: red; }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>Recipe Chatbot</h1>
                    <p class="error">Frontend files not found. Please ensure index.html is in the frontend directory.</p>
                </div>
            </body>
            </html>
            """)
    except Exception as e:
        logger.error(f"Error serving frontend: {e}")
        return HTMLResponse(f"<h1>Error: {e}</h1>")

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint for recipe recommendations."""
    try:
        if not model_initialized:
            raise HTTPException(status_code=503, detail="Model not initialized")
        
        if use_lightweight:
            # Use lightweight model
            lightweight_model = get_lightweight_model()
            response_text = lightweight_model.generate_response(request.message)
            
            # Try to extract recipe information
            recipe_info = None
            confidence = 0.7  # Lower confidence for rule-based system
            
            # Look for recipe in the response
            if "**" in response_text and "Ingredients:" in response_text:
                # Extract recipe name
                lines = response_text.split('\n')
                recipe_name = None
                for line in lines:
                    if line.startswith('**') and line.endswith('**'):
                        recipe_name = line.strip('*')
                        break
                
                if recipe_name:
                    # Try to find the full recipe in our database
                    recipe_info = lightweight_model.find_matching_recipes(
                        request.message.lower().split()
                    )
                    if recipe_info:
                        recipe_info = recipe_info[0]['recipe']
            
            return ChatResponse(
                response=response_text,
                recipe=recipe_info,
                confidence=confidence
            )
        else:
            # Use ML model
            handler = get_model_handler()
            
            # Generate response using the model
            response_text = handler.generate_response(request.message)
            
            # Try to extract recipe information
            recipe_info = None
            confidence = 0.8  # Default confidence
            
            # Look for recipe in the response
            if "**" in response_text and "Ingredients:" in response_text:
                # Extract recipe name
                lines = response_text.split('\n')
                recipe_name = None
                for line in lines:
                    if line.startswith('**') and line.endswith('**'):
                        recipe_name = line.strip('*')
                        break
                
                if recipe_name:
                    # Try to find the full recipe in our database
                    recipe_info = handler.find_recipe_by_ingredients(
                        request.message.lower().split()
                    )
            
            return ChatResponse(
                response=response_text,
                recipe=recipe_info,
                confidence=confidence
            )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/recipe", response_model=RecipeResponse)
async def get_recipe(request: RecipeRequest):
    """Get recipe recommendations based on ingredients."""
    try:
        if use_lightweight:
            # Use lightweight model
            lightweight_model = get_lightweight_model()
            matches = lightweight_model.find_matching_recipes(request.ingredients)
            
            recipe = matches[0]['recipe'] if matches else None
            
            # Get additional suggestions
            suggestions = []
            for match in matches[1:4]:  # Next 3 matches
                suggestions.append({
                    "name": match['recipe']['name'],
                    "description": match['recipe']['description'],
                    "matching_ingredients": match['matches']
                })
            
            return RecipeResponse(
                recipe=recipe,
                suggestions=suggestions
            )
        else:
            # Use ML model
            handler = get_model_handler()
            
            # Find best matching recipe
            recipe = handler.find_recipe_by_ingredients(request.ingredients)
            
            # Get additional suggestions
            suggestions = []
            try:
                with open('data/recipes.json', 'r', encoding='utf-8') as f:
                    all_recipes = json.load(f)
                
                # Find recipes with some ingredient overlap
                for r in all_recipes:
                    if r != recipe:  # Don't include the main recipe
                        recipe_ingredients = [ing.lower() for ing in r['ingredients']]
                        user_ingredients = [ing.lower() for ing in request.ingredients]
                        
                        matches = sum(1 for ing in user_ingredients 
                                    if any(ing in recipe_ing for recipe_ing in recipe_ingredients))
                        
                        if matches > 0:
                            suggestions.append({
                                "name": r['name'],
                                "description": r['description'],
                                "matching_ingredients": matches
                            })
                
                # Sort by number of matching ingredients
                suggestions.sort(key=lambda x: x['matching_ingredients'], reverse=True)
                suggestions = suggestions[:3]  # Top 3 suggestions
                
            except Exception as e:
                logger.warning(f"Could not load suggestions: {e}")
            
            return RecipeResponse(
                recipe=recipe,
                suggestions=suggestions
            )
        
    except Exception as e:
        logger.error(f"Error in recipe endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/recipes")
async def list_recipes():
    """Get list of all available recipes."""
    try:
        with open('data/recipes.json', 'r', encoding='utf-8') as f:
            recipes = json.load(f)
        
        # Return simplified recipe list
        recipe_list = []
        for recipe in recipes:
            recipe_list.append({
                "name": recipe['name'],
                "description": recipe['description'],
                "ingredients": recipe['ingredients']
            })
        
        return {"recipes": recipe_list}
        
    except Exception as e:
        logger.error(f"Error listing recipes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_initialized": model_initialized,
        "use_lightweight": use_lightweight,
        "version": "1.0.0"
    }

@app.get("/api/ingredients")
async def get_ingredients():
    """Get list of all available ingredients."""
    try:
        with open('data/recipes.json', 'r', encoding='utf-8') as f:
            recipes = json.load(f)
        
        # Extract all unique ingredients
        all_ingredients = set()
        for recipe in recipes:
            for ingredient in recipe['ingredients']:
                all_ingredients.add(ingredient.lower())
        
        return {"ingredients": sorted(list(all_ingredients))}
        
    except Exception as e:
        logger.error(f"Error getting ingredients: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

# Serve static files directly
@app.get("/style.css")
async def get_css():
    css_path = Path(__file__).parent.parent / "frontend" / "style.css"
    if css_path.exists():
        return FileResponse(css_path, media_type="text/css")
    raise HTTPException(status_code=404, detail="CSS file not found")

@app.get("/script.js")
async def get_js():
    js_path = Path(__file__).parent.parent / "frontend" / "script.js"
    if js_path.exists():
        return FileResponse(js_path, media_type="application/javascript")
    raise HTTPException(status_code=404, detail="JavaScript file not found")

if __name__ == "__main__":
    import uvicorn
    
    # Ensure we're in the right directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    logger.info("Starting Recipe Chatbot API server...")
    logger.info("Server will be available at: http://localhost:8000")
    logger.info("API documentation at: http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
