"""
Data preparation utilities for recipe chatbot fine-tuning.
Converts recipe data into training format for the language model.
"""

import json
import pandas as pd
from typing import List, Dict, Any
import re

def load_recipes(file_path: str) -> List[Dict[str, Any]]:
    """Load recipes from JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def create_training_prompts(recipes: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Convert recipes into training prompts and responses."""
    training_data = []
    
    for recipe in recipes:
        # Create various prompt formats
        ingredients_text = ", ".join(recipe['ingredients'])
        
        # Format 1: Direct ingredient query
        prompt1 = f"I have {ingredients_text}. What can I make?"
        response1 = create_recipe_response(recipe)
        training_data.append({
            "prompt": prompt1,
            "response": response1
        })
        
        # Format 2: Specific ingredient mention
        for ingredient in recipe['ingredients'][:3]:  # Use first 3 ingredients
            prompt2 = f"What can I cook with {ingredient}?"
            response2 = f"You can make {recipe['name']} with {ingredient}. {create_recipe_response(recipe)}"
            training_data.append({
                "prompt": prompt2,
                "response": response2
            })
        
        # Format 3: General recipe request
        prompt3 = f"Give me a recipe for {recipe['name'].lower()}"
        response3 = create_recipe_response(recipe)
        training_data.append({
            "prompt": prompt3,
            "response": response3
        })
        
        # Format 4: Ingredient combination
        if len(recipe['ingredients']) >= 2:
            main_ingredients = recipe['ingredients'][:2]
            prompt4 = f"I have {main_ingredients[0]} and {main_ingredients[1]}. Any recipe ideas?"
            response4 = f"Perfect! You can make {recipe['name']}. {create_recipe_response(recipe)}"
            training_data.append({
                "prompt": prompt4,
                "response": response4
            })
    
    return training_data

def create_recipe_response(recipe: Dict[str, Any]) -> str:
    """Create a formatted response for a recipe."""
    ingredients_list = "\n".join([f"- {ingredient}" for ingredient in recipe['ingredients']])
    instructions_list = "\n".join([f"{i+1}. {instruction}" for i, instruction in enumerate(recipe['instructions'])])
    
    response = f"""
{recipe['name']}

{recipe['description']}

Ingredients:
{ingredients_list}

Instructions:
{instructions_list}
"""
    return response.strip()

def create_conversation_data(training_data: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Convert training data into conversation format."""
    conversations = []
    
    for item in training_data:
        conversation = {
            "conversation": [
                {
                    "role": "user",
                    "content": item["prompt"]
                },
                {
                    "role": "assistant", 
                    "content": item["response"]
                }
            ]
        }
        conversations.append(conversation)
    
    return conversations

def save_training_data(data: List[Dict[str, Any]], output_path: str):
    """Save training data to JSON file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def create_ingredient_variations(recipes: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Create additional training data with ingredient variations."""
    variations = []
    
    ingredient_synonyms = {
        "eggs": ["egg", "chicken eggs"],
        "onions": ["onion", "yellow onion", "white onion"],
        "tomatoes": ["tomato", "fresh tomatoes", "ripe tomatoes"],
        "cheese": ["cheese", "grated cheese", "shredded cheese"],
        "chicken": ["chicken breast", "chicken meat", "chicken pieces"],
        "rice": ["white rice", "cooked rice", "jasmine rice"],
        "pasta": ["spaghetti", "noodles", "pasta noodles"],
        "basil": ["fresh basil", "basil leaves", "sweet basil"]
    }
    
    for recipe in recipes:
        for ingredient in recipe['ingredients']:
            if ingredient in ingredient_synonyms:
                for synonym in ingredient_synonyms[ingredient]:
                    prompt = f"What can I make with {synonym}?"
                    response = f"With {synonym}, you can make {recipe['name']}. {create_recipe_response(recipe)}"
                    variations.append({
                        "prompt": prompt,
                        "response": response
                    })
    
    return variations

def main():
    """Main function to prepare all training data."""
    print("Loading recipes...")
    recipes = load_recipes('recipes.json')
    print(f"Loaded {len(recipes)} recipes")
    
    print("Creating training prompts...")
    training_data = create_training_prompts(recipes)
    print(f"Created {len(training_data)} training examples")
    
    print("Creating ingredient variations...")
    variations = create_ingredient_variations(recipes)
    print(f"Created {len(variations)} variation examples")
    
    # Combine all training data
    all_training_data = training_data + variations
    
    print("Converting to conversation format...")
    conversations = create_conversation_data(all_training_data)
    
    print("Saving training data...")
    save_training_data(conversations, 'training_conversations.json')
    save_training_data(all_training_data, 'training_data.json')
    
    print(f"Total training examples: {len(all_training_data)}")
    print("Data preparation complete!")

if __name__ == "__main__":
    main()
