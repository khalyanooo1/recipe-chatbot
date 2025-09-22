"""
Lightweight model handler for systems with limited resources.
Uses rule-based matching and simple text generation instead of heavy ML models.
"""

import json
import re
import random
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class LightweightRecipeModel:
    def __init__(self):
        self.recipes = []
        self.ingredient_synonyms = {
            "eggs": ["egg", "chicken eggs", "hen eggs"],
            "onions": ["onion", "yellow onion", "white onion", "red onion"],
            "tomatoes": ["tomato", "fresh tomatoes", "ripe tomatoes", "cherry tomatoes"],
            "cheese": ["cheese", "grated cheese", "shredded cheese", "mozzarella", "cheddar"],
            "chicken": ["chicken breast", "chicken meat", "chicken pieces", "chicken thighs"],
            "rice": ["white rice", "cooked rice", "jasmine rice", "basmati rice"],
            "pasta": ["spaghetti", "noodles", "pasta noodles", "penne", "fettuccine"],
            "basil": ["fresh basil", "basil leaves", "sweet basil", "dried basil"],
            "garlic": ["garlic cloves", "minced garlic", "garlic powder"],
            "butter": ["unsalted butter", "salted butter", "margarine", "ghee", "clarified butter"],
            "ghee": ["ghee", "clarified butter", "desi ghee"],
            "curd": ["curd", "yogurt", "dahi", "plain yogurt", "greek yogurt"],
            "lemon": ["lemon", "lemon juice", "fresh lemon", "lime", "lime juice"],
            "curry leaves": ["curry leaves", "curry leaf", "kadi patta", "sweet neem leaves"],
            "coconut": ["coconut", "coconut milk", "coconut oil", "coconut cream", "grated coconut", "fresh coconut"],
            "mutton": ["mutton", "lamb", "goat meat", "mutton pieces", "lamb pieces"],
            "beef": ["beef", "beef pieces", "beef chunks", "beef cubes"],
            "fish": ["fish", "fish pieces", "fish fillets", "fish chunks"],
            "paneer": ["paneer", "cottage cheese", "paneer cubes", "fresh paneer"],
            "lentils": ["lentils", "dal", "lentil", "masoor dal", "toor dal", "moong dal"],
            "chickpeas": ["chickpeas", "chana", "garbanzo beans", "chickpea"],
            "kidney beans": ["kidney beans", "rajma", "red kidney beans", "rajma beans"],
            "potatoes": ["potatoes", "potato", "aloo", "potato pieces"],
            "cauliflower": ["cauliflower", "gobi", "cauliflower florets", "cauliflower pieces"],
            "mushrooms": ["mushrooms", "mushroom", "button mushrooms", "cremini mushrooms"],
            "spinach": ["spinach", "palak", "fresh spinach", "spinach leaves"],
            "mixed vegetables": ["mixed vegetables", "vegetables", "assorted vegetables", "veg mix"],
            "brinjal": ["brinjal", "eggplant", "aubergine", "baingan"],
            "okra": ["okra", "lady finger", "bhindi"],
            "eggs": ["eggs", "egg", "boiled eggs", "fresh eggs"],
            "oil": ["vegetable oil", "olive oil", "cooking oil"],
            "salt": ["sea salt", "table salt", "kosher salt"],
            "pepper": ["black pepper", "ground pepper", "peppercorns"]
        }
        
        self.cooking_tips = [
            " Pro tip: Always taste your food while cooking and adjust seasoning as needed!",
            " Pro tip: Let meat rest for a few minutes after cooking for juicier results!",
            " Pro tip: Keep your knives sharp - it makes cooking safer and more enjoyable!",
            " Pro tip: Mise en place - prepare all ingredients before you start cooking!",
            " Pro tip: Don't be afraid to experiment with herbs and spices!",
            " Pro tip: Use fresh ingredients when possible for the best flavor!",
            " Pro tip: Clean as you go to keep your cooking space organized!",
            " Pro tip: Season your food in layers for maximum flavor!"
        ]
        
        self.load_recipes()
    
    def load_recipes(self):
        """Load recipes from JSON file."""
        try:
            with open('data/recipes.json', 'r', encoding='utf-8') as f:
                self.recipes = json.load(f)
            logger.info(f"Loaded {len(self.recipes)} recipes")
        except Exception as e:
            logger.error(f"Error loading recipes: {e}")
            self.recipes = []
    
    def normalize_ingredient(self, ingredient: str) -> str:
        """Normalize ingredient name for better matching."""
        ingredient = ingredient.lower().strip()
        
        # Check for synonyms
        for canonical, synonyms in self.ingredient_synonyms.items():
            if ingredient in synonyms or any(syn in ingredient for syn in synonyms):
                return canonical
        
        return ingredient
    
    def find_matching_recipes(self, ingredients: List[str]) -> List[Dict[str, Any]]:
        """Find recipes that match the given ingredients."""
        if not ingredients:
            return []
        
        normalized_ingredients = [self.normalize_ingredient(ing) for ing in ingredients]
        matches = []
        
        for recipe in self.recipes:
            recipe_ingredients = [self.normalize_ingredient(ing) for ing in recipe['ingredients']]
            
            # Calculate match score with better prioritization
            matches_count = 0
            exact_matches = 0
            primary_matches = 0  # Matches with the main ingredients user mentioned
            
            for user_ing in normalized_ingredients:
                for recipe_ing in recipe_ingredients:
                    if user_ing == recipe_ing:  # Exact match
                        exact_matches += 1
                        matches_count += 1
                        primary_matches += 1
                        break
                    elif user_ing in recipe_ing or recipe_ing in user_ing:  # Partial match
                        matches_count += 1
                        primary_matches += 1
                        break
            
            if matches_count > 0:
                # Strongly prioritize recipes that match ALL user ingredients
                # Heavily penalize recipes that have many extra ingredients not mentioned by user
                extra_ingredients = len(recipe_ingredients) - primary_matches
                
                # If recipe matches all user ingredients, give it a huge boost
                if primary_matches == len(normalized_ingredients):
                    # Heavily penalize recipes with many extra ingredients
                    # Also give bonus for recipes with fewer total ingredients
                    total_ingredients = len(recipe_ingredients)
                    
                    # Give extra bonus if recipe name contains user ingredients
                    recipe_name_lower = recipe['name'].lower()
                    name_bonus = 0
                    
                    # Check if recipe name contains ALL user ingredients (with pluralization)
                    all_ingredients_in_name = all(
                        user_ing in recipe_name_lower or 
                        user_ing + 's' in recipe_name_lower or
                        (user_ing.endswith('s') and user_ing[:-1] in recipe_name_lower) or
                        (user_ing.endswith('es') and user_ing[:-2] in recipe_name_lower)
                        for user_ing in normalized_ingredients
                    )
                    if all_ingredients_in_name:
                        name_bonus += 20  # Big bonus for recipes with all ingredients in name
                    else:
                        for user_ing in normalized_ingredients:
                            if user_ing in recipe_name_lower:
                                # Give more bonus for primary ingredients (first mentioned)
                                if user_ing == normalized_ingredients[0]:
                                    name_bonus += 10
                                else:
                                    name_bonus += 5
                    
                    score = 100 + exact_matches * 10 - extra_ingredients * 3.0 + (10 - total_ingredients) * 0.5 + name_bonus
                else:
                    score = (exact_matches * 3 + primary_matches * 2) / len(normalized_ingredients) - (extra_ingredients * 0.5)
                
                matches.append({
                    'recipe': recipe,
                    'score': score,
                    'matches': matches_count,
                    'exact_matches': exact_matches,
                    'primary_matches': primary_matches
                })
        
        # Sort by score (highest first)
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches
    
    def generate_response(self, prompt: str) -> str:
        """Generate a response based on the prompt."""
        prompt_lower = prompt.lower()
        
        # Extract ingredients from prompt
        ingredients = self.extract_ingredients(prompt)
        
        if not ingredients:
            return self.generate_general_response(prompt)
        
        # Find matching recipes
        matches = self.find_matching_recipes(ingredients)
        
        if not matches:
            return self.generate_no_match_response(ingredients)
        
        # Check if we have a good match (high score)
        best_match = matches[0]
        if best_match['score'] < 50:  # Low score means poor match
            # Generate creative suggestions instead of forcing a poor match
            return self.generate_no_match_response(ingredients)
        
        # Generate response with best match
        recipe = best_match['recipe']
        
        response = self.format_recipe_response(recipe, ingredients)
        
        # Add additional suggestions if available
        if len(matches) > 1:
            response += self.add_suggestions(matches[1:3])  # Top 2 additional suggestions
        
        # Add random cooking tip
        response += f"\n\n{random.choice(self.cooking_tips)}"
        
        return response
    
    def extract_ingredients(self, text: str) -> List[str]:
        """Extract ingredients from text using flexible pattern matching."""
        # Common patterns for ingredient mentions
        patterns = [
            r"i have ([^.?!]+)",
            r"i've got ([^.?!]+)",
            r"i got ([^.?!]+)",
            r"what can i make with ([^?]+)",
            r"cook with ([^?]+)",
            r"ingredients? ([^.?!]+)",
            r"have ([^.?!]+) in my kitchen",
            r"got ([^.?!]+) at home",
            r"need a ([^with]+) with ([^?]+)",
            r"vegetarian dish with ([^?]+)",
            r"dish with ([^?]+)",
            r"something with ([^?]+)",
            r"make with ([^?]+)",
            r"using ([^?]+)",
            r"having ([^.?!]+)",
            r"am having ([^.?!]+)"
        ]
        
        ingredients = []
        text_lower = text.lower()
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle patterns that capture multiple groups
                    for group in match:
                        if group:
                            items = re.split(r'[,;]|\sand\s|\sor\s|\s&\s', group)
                            for item in items:
                                item = item.strip()
                                if item and len(item) > 1:
                                    ingredients.append(item)
                else:
                    # Handle single group patterns
                    items = re.split(r'[,;]|\sand\s|\sor\s|\s&\s', match)
                    for item in items:
                        item = item.strip()
                        if item and len(item) > 1:
                            ingredients.append(item)
        
        # If no patterns matched, try to extract individual words that might be ingredients
        if not ingredients:
            words = text_lower.split()
            for word in words:
                if len(word) > 2 and any(word in synonyms for synonyms in self.ingredient_synonyms.values()):
                    ingredients.append(word)
        
        # Also check for common ingredient words in the text
        if not ingredients:
            for canonical, synonyms in self.ingredient_synonyms.items():
                for synonym in synonyms:
                    if synonym in text_lower:
                        ingredients.append(canonical)
                        break
        
        return list(set(ingredients))  # Remove duplicates
    
    def format_recipe_response(self, recipe: Dict[str, Any], user_ingredients: List[str]) -> str:
        """Format a recipe response."""
        ingredients_list = "\n".join([f"• {ingredient}" for ingredient in recipe['ingredients']])
        instructions_list = "\n".join([f"{i+1}. {instruction}" for i, instruction in enumerate(recipe['instructions'])])
        
        # Find which user ingredients are used
        used_ingredients = []
        for user_ing in user_ingredients:
            for recipe_ing in recipe['ingredients']:
                if user_ing.lower() in recipe_ing.lower() or recipe_ing.lower() in user_ing.lower():
                    used_ingredients.append(user_ing)
                    break
        
        used_ingredients_text = ", ".join(used_ingredients) if used_ingredients else "some of your ingredients"
        
        response = f"""Perfect! I found a great recipe for you using {used_ingredients_text}:

**{recipe['name']}**

{recipe['description']}

**Ingredients you'll need:**
{ingredients_list}

**Instructions:**
{instructions_list}"""
        
        return response
    
    def add_suggestions(self, additional_matches: List[Dict[str, Any]]) -> str:
        """Add suggestions for other recipes."""
        if not additional_matches:
            return ""
        
        suggestions = []
        for match in additional_matches:
            recipe = match['recipe']
            suggestions.append(f"• {recipe['name']} (needs {', '.join(recipe['ingredients'][:3])}...)")
        
        return f"\n\n**Other recipes you might like:**\n" + "\n".join(suggestions)
    
    def generate_general_response(self, prompt: str) -> str:
        """Generate a general response when no ingredients are detected."""
        responses = [
            "I'd be happy to help you find a recipe! Could you tell me what ingredients you have available? For example, you could say 'I have eggs and onions' or 'What can I make with chicken and rice?'",
            "To suggest the perfect recipe, I need to know what ingredients you have. Just tell me what's in your kitchen!",
            "I'm here to help you cook! What ingredients do you have on hand? I can suggest some delicious recipes based on what you have."
        ]
        
        return random.choice(responses)
    
    def generate_no_match_response(self, ingredients: List[str]) -> str:
        """Generate response when no recipes match the ingredients - be creative like ChatGPT."""
        ingredients_text = ", ".join(ingredients)
        
        # Try to generate a creative recipe like ChatGPT
        creative_recipe = self.generate_creative_recipe(ingredients)
        
        if creative_recipe:
            return creative_recipe
        
        # Fallback to suggestions
        suggestions = self.generate_creative_suggestions(ingredients)
        
        if suggestions:
            return f"""I don't have an exact recipe for {ingredients_text}, but I can suggest some creative dishes you could make with these ingredients:

{suggestions}

**Pro tip:** You can also try:
• Making a simple stir-fry with these ingredients
• Adding them to rice or pasta
• Creating a flavorful curry or soup
• Using them as a base for a salad

Would you like me to suggest a specific cooking method or help you create a custom recipe with these ingredients?"""
        else:
            responses = [
                f"I don't have a specific recipe for {ingredients_text}, but you can create something delicious! Try making a simple stir-fry, curry, or soup with these ingredients. What cooking method interests you?",
                f"While I don't have an exact recipe for {ingredients_text}, these ingredients work great together! You could make a flavorful curry, stir-fry, or even a soup. What type of dish are you in the mood for?",
                f"Great ingredients! {ingredients_text} can be combined in many ways. You could create a curry, stir-fry, or even a rice dish. What cooking style do you prefer?"
            ]
            return random.choice(responses)
    
    def generate_creative_suggestions(self, ingredients: List[str]) -> str:
        """Generate creative dish suggestions based on ingredients."""
        suggestions = []
        ingredients_lower = [ing.lower() for ing in ingredients]
        
        # Check for meat + rice combinations
        if "mutton" in ingredients_lower or "lamb" in ingredients_lower:
            if "rice" in ingredients_lower:
                suggestions.append("• **Mutton Biryani** - Aromatic rice dish with spiced mutton")
                suggestions.append("• **Mutton Pulao** - Simple one-pot mutton and rice dish")
                suggestions.append("• **Mutton Curry with Rice** - Spicy mutton curry served with rice")
            else:
                suggestions.append("• **Mutton Curry** - Spicy and flavorful mutton curry")
                suggestions.append("• **Mutton Stew** - Hearty mutton stew with vegetables")
        
        if "beef" in ingredients_lower:
            if "rice" in ingredients_lower:
                suggestions.append("• **Beef Biryani** - Aromatic rice dish with spiced beef")
                suggestions.append("• **Beef Pulao** - Simple one-pot beef and rice dish")
            else:
                suggestions.append("• **Beef Curry** - Spicy and flavorful beef curry")
                suggestions.append("• **Beef Stew** - Hearty beef stew with vegetables")
        
        if "fish" in ingredients_lower:
            suggestions.append("• **Fish Curry** - Creamy South Indian fish curry with coconut milk")
            suggestions.append("• **Fish Fry** - Crispy fried fish with spices")
            if "rice" in ingredients_lower:
                suggestions.append("• **Fish Curry with Rice** - Fish curry served with steamed rice")
        
        # Check for chicken + rice combinations
        if "chicken" in ingredients_lower:
            if "rice" in ingredients_lower:
                suggestions.append("• **Chicken Biryani** - Fragrant rice with spiced chicken")
                suggestions.append("• **Chicken Fried Rice** - Quick and easy fried rice with chicken")
                suggestions.append("• **Chicken Pulao** - Simple one-pot chicken and rice dish")
            else:
                suggestions.append("• **Chicken Curry** - Spicy chicken curry")
                suggestions.append("• **Chicken Tikka Masala** - Creamy chicken tikka in tomato-based gravy")
                suggestions.append("• **Chicken Stir-fry** - Quick chicken stir-fry")
        
        # Check for paneer combinations
        if "paneer" in ingredients_lower:
            suggestions.append("• **Paneer Butter Masala** - Rich and creamy paneer in tomato-based gravy")
            if "spinach" in ingredients_lower:
                suggestions.append("• **Palak Paneer** - Creamy spinach curry with paneer")
            if "rice" in ingredients_lower:
                suggestions.append("• **Paneer Biryani** - Aromatic rice dish with spiced paneer")
        
        # Check for lentil combinations
        if "lentils" in ingredients_lower or "dal" in ingredients_lower:
            suggestions.append("• **Dal Tadka** - Tempered lentil curry with aromatic spices")
            if "rice" in ingredients_lower:
                suggestions.append("• **Dal Rice** - Simple lentil curry served with rice")
        
        # Check for bean combinations
        if "chickpeas" in ingredients_lower or "chana" in ingredients_lower:
            suggestions.append("• **Chana Masala** - Spicy chickpea curry with aromatic spices")
            if "rice" in ingredients_lower:
                suggestions.append("• **Chana Rice** - Chickpea curry served with rice")
        
        if "kidney beans" in ingredients_lower or "rajma" in ingredients_lower:
            suggestions.append("• **Rajma Curry** - Creamy kidney bean curry with rich gravy")
            if "rice" in ingredients_lower:
                suggestions.append("• **Rajma Rice** - Kidney bean curry served with rice")
        
        # Check for vegetable combinations
        if "potatoes" in ingredients_lower and "cauliflower" in ingredients_lower:
            suggestions.append("• **Aloo Gobi** - Spicy potato and cauliflower curry")
        
        if "mushrooms" in ingredients_lower:
            suggestions.append("• **Mushroom Curry** - Creamy mushroom curry with coconut milk")
            if "rice" in ingredients_lower:
                suggestions.append("• **Mushroom Rice** - Mushroom curry served with rice")
        
        if "spinach" in ingredients_lower:
            suggestions.append("• **Palak Curry** - Creamy spinach curry")
            if "paneer" in ingredients_lower:
                suggestions.append("• **Palak Paneer** - Creamy spinach curry with paneer")
        
        if "mixed vegetables" in ingredients_lower or "vegetables" in ingredients_lower:
            suggestions.append("• **Mixed Vegetable Curry** - Hearty mixed vegetable curry with aromatic spices")
            if "rice" in ingredients_lower:
                suggestions.append("• **Vegetable Pulao** - Colorful rice dish with mixed vegetables")
        
        # Check for egg combinations
        if "eggs" in ingredients_lower:
            suggestions.append("• **Egg Curry** - Spicy egg curry with rich tomato gravy")
            if "rice" in ingredients_lower:
                suggestions.append("• **Egg Fried Rice** - Quick and easy fried rice with eggs")
        
        # Check for South Indian combinations
        if "curry leaves" in ingredients_lower:
            if any(ing in ["coconut", "coconut milk", "coconut oil"] for ing in ingredients_lower):
                suggestions.append("• **Coconut Curry** - A South Indian style curry with coconut milk and curry leaves")
            if "onion" in ingredients_lower and "rice" in ingredients_lower:
                suggestions.append("• **Tempered Rice** - Rice with curry leaves, onions, and spices")
        
        if "coconut" in ingredients_lower:
            if "onion" in ingredients_lower and "rice" in ingredients_lower:
                suggestions.append("• **Coconut Rice** - Fragrant rice cooked with coconut and onions")
                suggestions.append("• **Coconut Chutney** - A South Indian condiment with coconut and onions")
        
        # Check for vegetarian rice dishes
        if "rice" in ingredients_lower and not any(meat in ingredients_lower for meat in ["mutton", "lamb", "chicken", "beef", "pork"]):
            if "onion" in ingredients_lower:
                suggestions.append("• **Caramelized Onion Rice** - Rice with sweet caramelized onions")
            if "lemon" in ingredients_lower:
                suggestions.append("• **Lemon Rice** - Tangy South Indian lemon rice")
            if "tomato" in ingredients_lower:
                suggestions.append("• **Tomato Rice** - Flavorful tomato-based rice dish")
        
        # Check for curry combinations
        if any(ing in ingredients_lower for ing in ["curry leaves", "coconut", "onion", "tomato"]):
            if not any(meat in ingredients_lower for meat in ["mutton", "lamb", "chicken", "beef", "pork"]):
                suggestions.append("• **Mixed Vegetable Curry** - A hearty curry with your available vegetables")
                suggestions.append("• **Coconut Curry** - A creamy curry with coconut milk")
        
        return "\n".join(suggestions) if suggestions else ""
    
    def generate_creative_recipe(self, ingredients: List[str]) -> str:
        """Generate a creative recipe like ChatGPT - hallucinate based on ingredients."""
        ingredients_lower = [ing.lower() for ing in ingredients]
        ingredients_text = ", ".join(ingredients)
        
        # Special creative recipes for specific combinations
        if "fish" in ingredients_lower and "brinjal" in ingredients_lower:
            return f"""**Fish Curry with Brinjal**

Cook brinjal cubes with onion, tomato, and spices.

Add coconut milk or tamarind for tang.

Drop in your fish pieces at the end so they stay soft and juicy.

**Quick Method:**
1. Sauté brinjal cubes until golden
2. Add onions, tomatoes, and curry spices
3. Pour in coconut milk or tamarind water
4. Simmer until brinjal is tender
5. Gently add fish pieces and cook for 5-7 minutes
6. Garnish with fresh coriander

**Pro tip:** Add the fish last to keep it tender and prevent overcooking!"""
        
        if "fish" in ingredients_lower and "okra" in ingredients_lower:
            return f"""**Fish and Okra Curry**

Sauté okra until crispy, then add to fish curry.

The okra adds a nice texture contrast to the tender fish.

**Quick Method:**
1. Cut okra and fry until crispy
2. Make a curry base with onions, tomatoes, and spices
3. Add coconut milk or tamarind
4. Add fish pieces and cook until done
5. Stir in the crispy okra at the end
6. Serve hot with rice

**Pro tip:** Fry okra separately to keep it crispy!"""
        
        if "chicken" in ingredients_lower and "mushrooms" in ingredients_lower:
            return f"""**Chicken and Mushroom Stir-fry**

Sauté chicken with mushrooms, garlic, and soy sauce.

Quick, healthy, and packed with umami flavor.

**Quick Method:**
1. Cut chicken into strips
2. Sauté mushrooms until golden
3. Add chicken and cook until done
4. Add garlic, ginger, and soy sauce
5. Toss everything together
6. Garnish with green onions

**Pro tip:** Use high heat for a good sear on the mushrooms!"""
        
        if "paneer" in ingredients_lower and "mushrooms" in ingredients_lower:
            return f"""**Paneer Mushroom Masala**

Sauté paneer and mushrooms in a rich tomato-based gravy.

Perfect vegetarian comfort food.

**Quick Method:**
1. Fry paneer cubes until golden
2. Sauté mushrooms until tender
3. Make a masala with onions, tomatoes, and spices
4. Add cream or coconut milk
5. Add paneer and mushrooms
6. Simmer for 5 minutes

**Pro tip:** Add a pinch of sugar to balance the acidity!"""
        
        if "eggs" in ingredients_lower and "spinach" in ingredients_lower:
            return f"""**Spinach and Egg Scramble**

Sauté spinach with garlic, then scramble eggs into it.

Simple, nutritious, and delicious.

**Quick Method:**
1. Sauté spinach with garlic until wilted
2. Beat eggs with salt and pepper
3. Pour eggs over spinach
4. Scramble gently until set
5. Add cheese if desired
6. Serve hot with toast

**Pro tip:** Don't overcook the eggs - they should be creamy!"""
        
        if "potatoes" in ingredients_lower and "eggs" in ingredients_lower:
            return f"""**Potato and Egg Curry**

Boil potatoes, add to spiced tomato gravy, then drop in eggs.

Hearty and satisfying comfort food.

**Quick Method:**
1. Boil and cube potatoes
2. Make curry base with onions, tomatoes, and spices
3. Add potatoes and simmer
4. Crack eggs directly into the curry
5. Cover and cook until eggs are set
6. Garnish with fresh herbs

**Pro tip:** Let the eggs poach in the curry for extra flavor!"""
        
        # Generic creative recipe for other combinations
        if len(ingredients) >= 2:
            main_ingredient = ingredients[0]
            secondary_ingredient = ingredients[1] if len(ingredients) > 1 else "vegetables"
            
            return f"""**{main_ingredient.title()} and {secondary_ingredient.title()} Curry**

Sauté {secondary_ingredient} with onions and spices, then add {main_ingredient}.

A simple, flavorful dish that's easy to make.

**Quick Method:**
1. Heat oil in a pan
2. Add onions and cook until golden
3. Add {secondary_ingredient} and cook until tender
4. Add your favorite spices (turmeric, cumin, coriander)
5. Add {main_ingredient} and cook until done
6. Adjust seasoning and serve hot

**Pro tip:** Add a splash of coconut milk or cream for richness!"""
        
        return ""
    
    def get_available_ingredients(self) -> List[str]:
        """Get list of all available ingredients."""
        all_ingredients = set()
        for recipe in self.recipes:
            for ingredient in recipe['ingredients']:
                all_ingredients.add(ingredient.lower())
        return sorted(list(all_ingredients))
    
    def get_random_recipe(self) -> Dict[str, Any]:
        """Get a random recipe."""
        return random.choice(self.recipes) if self.recipes else None

# Global lightweight model instance
lightweight_model = None

def get_lightweight_model() -> LightweightRecipeModel:
    """Get or create the lightweight model instance."""
    global lightweight_model
    if lightweight_model is None:
        lightweight_model = LightweightRecipeModel()
    return lightweight_model

if __name__ == "__main__":
    # Test the lightweight model
    model = LightweightRecipeModel()
    
    test_prompts = [
        "I have eggs and onions. What can I make?",
        "What can I cook with chicken and rice?",
        "I need a vegetarian dish with tomatoes and basil",
        "I have some cheese and pasta"
    ]
    
    print("🧪 Testing Lightweight Recipe Model")
    print("=" * 40)
    
    for prompt in test_prompts:
        print(f"\n Prompt: {prompt}")
        response = model.generate_response(prompt)
        print(f"🤖 Response: {response}")
        print("-" * 40)
