"""
Fine-tuning script for the recipe chatbot model.
Trains the model on recipe data using LoRA for efficient fine-tuning.
"""

import os
import sys
import json
import logging
from pathlib import Path

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model_handler import RecipeModelHandler
from data.prepare_data import main as prepare_data

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Main fine-tuning pipeline."""
    logger.info("Starting recipe chatbot fine-tuning pipeline")
    
    # Step 1: Prepare training data
    logger.info("Step 1: Preparing training data...")
    try:
        os.chdir(os.path.join(os.path.dirname(__file__), 'data'))
        prepare_data()
        os.chdir(os.path.dirname(os.path.dirname(__file__)))
        logger.info("Training data prepared successfully")
    except Exception as e:
        logger.error(f"Error preparing data: {e}")
        return False
    
    # Step 2: Initialize model handler
    logger.info("Step 2: Initializing model...")
    handler = RecipeModelHandler()
    
    if not handler.load_model():
        logger.error("Failed to load base model")
        return False
    
    # Step 3: Setup LoRA for efficient fine-tuning
    logger.info("Step 3: Setting up LoRA...")
    if not handler.setup_lora():
        logger.error("Failed to setup LoRA")
        return False
    
    # Step 4: Fine-tune the model
    logger.info("Step 4: Starting fine-tuning...")
    data_path = "backend/data/training_conversations.json"
    
    # Adjust parameters based on available resources
    batch_size = 2 if torch.cuda.is_available() else 1
    num_epochs = 2  # Reduced for faster training
    
    success = handler.fine_tune(
        data_path=data_path,
        output_dir="./recipe_model",
        num_epochs=num_epochs,
        batch_size=batch_size,
        learning_rate=5e-5
    )
    
    if success:
        logger.info("Fine-tuning completed successfully!")
        logger.info("Model saved to ./recipe_model")
        
        # Test the fine-tuned model
        logger.info("Testing fine-tuned model...")
        test_prompts = [
            "I have eggs and onions. What can I make?",
            "What can I cook with chicken and rice?",
            "I need a vegetarian dish with tomatoes and basil"
        ]
        
        for prompt in test_prompts:
            response = handler.generate_response(prompt)
            logger.info(f"Prompt: {prompt}")
            logger.info(f"Response: {response}")
            logger.info("-" * 50)
        
        return True
    else:
        logger.error("Fine-tuning failed")
        return False

def quick_setup():
    """Quick setup for testing without full fine-tuning."""
    logger.info("Setting up model for quick testing...")
    
    handler = RecipeModelHandler()
    
    if handler.load_model():
        logger.info("Base model loaded successfully")
        
        # Test with base model
        test_prompt = "I have eggs and onions. What can I make?"
        response = handler.generate_response(test_prompt)
        logger.info(f"Test response: {response}")
        
        return True
    else:
        logger.error("Failed to load base model")
        return False

if __name__ == "__main__":
    import torch
    
    # Check if we should do quick setup or full fine-tuning
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        success = quick_setup()
    else:
        success = main()
    
    if success:
        print("\n" + "="*60)
        print("SETUP COMPLETE!")
        print("="*60)
        print("You can now run the API server with:")
        print("python backend/main.py")
        print("\nOr test the model directly with:")
        print("python backend/model_handler.py")
    else:
        print("\n" + "="*60)
        print("SETUP FAILED!")
        print("="*60)
        print("Please check the error messages above and try again.")
        sys.exit(1)
