"""
Model handler for the recipe chatbot.
Manages model loading, inference, and fine-tuning operations.
"""

import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    TrainingArguments, 
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType
import json
import os
from typing import List, Dict, Any, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecipeModelHandler:
    def __init__(self, model_name: str = "microsoft/DialoGPT-small", device: str = None):
        """
        Initialize the model handler.
        
        Args:
            model_name: Hugging Face model name
            device: Device to run on ('cuda', 'cpu', or None for auto)
        """
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.tokenizer = None
        self.peft_model = None
        
        logger.info(f"Using device: {self.device}")
    
    def load_model(self):
        """Load the base model and tokenizer."""
        try:
            logger.info(f"Loading model: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None
            )
            
            # Add padding token if it doesn't exist
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            logger.info("Model loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def setup_lora(self, r: int = 16, lora_alpha: int = 32, lora_dropout: float = 0.1):
        """Setup LoRA (Low-Rank Adaptation) for efficient fine-tuning."""
        try:
            logger.info("Setting up LoRA configuration")
            lora_config = LoraConfig(
                task_type=TaskType.CAUSAL_LM,
                r=r,
                lora_alpha=lora_alpha,
                lora_dropout=lora_dropout,
                target_modules=["q_proj", "v_proj", "k_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
            )
            
            self.peft_model = get_peft_model(self.model, lora_config)
            self.peft_model.print_trainable_parameters()
            logger.info("LoRA setup complete")
            return True
        except Exception as e:
            logger.error(f"Error setting up LoRA: {e}")
            return False
    
    def prepare_dataset(self, data_path: str) -> torch.utils.data.Dataset:
        """Prepare dataset for training."""
        with open(data_path, 'r', encoding='utf-8') as f:
            conversations = json.load(f)
        
        # Convert conversations to text format
        texts = []
        for conv in conversations:
            text = ""
            for turn in conv['conversation']:
                if turn['role'] == 'user':
                    text += f"User: {turn['content']}\n"
                else:
                    text += f"Assistant: {turn['content']}\n"
            texts.append(text)
        
        # Tokenize texts
        def tokenize_function(examples):
            return self.tokenizer(
                examples['text'],
                truncation=True,
                padding=True,
                max_length=512,
                return_tensors="pt"
            )
        
        # Create dataset
        class RecipeDataset(torch.utils.data.Dataset):
            def __init__(self, texts, tokenizer):
                self.texts = texts
                self.tokenizer = tokenizer
            
            def __len__(self):
                return len(self.texts)
            
            def __getitem__(self, idx):
                text = self.texts[idx]
                encoding = self.tokenizer(
                    text,
                    truncation=True,
                    padding='max_length',
                    max_length=512,
                    return_tensors="pt"
                )
                return {
                    'input_ids': encoding['input_ids'].squeeze(),
                    'attention_mask': encoding['attention_mask'].squeeze(),
                    'labels': encoding['input_ids'].squeeze()
                }
        
        return RecipeDataset(texts, self.tokenizer)
    
    def fine_tune(self, data_path: str, output_dir: str = "./recipe_model", 
                  num_epochs: int = 3, batch_size: int = 4, learning_rate: float = 5e-5):
        """Fine-tune the model on recipe data."""
        try:
            logger.info("Starting fine-tuning process")
            
            # Prepare dataset
            dataset = self.prepare_dataset(data_path)
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir=output_dir,
                num_train_epochs=num_epochs,
                per_device_train_batch_size=batch_size,
                per_device_eval_batch_size=batch_size,
                warmup_steps=100,
                weight_decay=0.01,
                logging_dir=f"{output_dir}/logs",
                logging_steps=10,
                save_steps=500,
                evaluation_strategy="no",
                save_total_limit=2,
                load_best_model_at_end=False,
                report_to=None,
                fp16=self.device == "cuda",
                dataloader_pin_memory=False,
            )
            
            # Data collator
            data_collator = DataCollatorForLanguageModeling(
                tokenizer=self.tokenizer,
                mlm=False,
            )
            
            # Trainer
            trainer = Trainer(
                model=self.peft_model,
                args=training_args,
                train_dataset=dataset,
                data_collator=data_collator,
            )
            
            # Train
            logger.info("Training started...")
            trainer.train()
            
            # Save model
            trainer.save_model()
            self.tokenizer.save_pretrained(output_dir)
            
            logger.info(f"Fine-tuning complete. Model saved to {output_dir}")
            return True
            
        except Exception as e:
            logger.error(f"Error during fine-tuning: {e}")
            return False
    
    def load_fine_tuned_model(self, model_path: str):
        """Load a fine-tuned model."""
        try:
            logger.info(f"Loading fine-tuned model from {model_path}")
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None
            )
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            logger.info("Fine-tuned model loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading fine-tuned model: {e}")
            return False
    
    def generate_response(self, prompt: str, max_length: int = 200, temperature: float = 0.7) -> str:
        """Generate a response for the given prompt."""
        try:
            # Format prompt
            formatted_prompt = f"User: {prompt}\nAssistant:"
            
            # Tokenize
            inputs = self.tokenizer(
                formatted_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=400
            ).to(self.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    no_repeat_ngram_size=2
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the assistant's response
            if "Assistant:" in response:
                response = response.split("Assistant:")[-1].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I'm sorry, I encountered an error while generating a response. Please try again."
    
    def find_recipe_by_ingredients(self, ingredients: List[str]) -> Optional[Dict[str, Any]]:
        """Find a recipe based on available ingredients."""
        # Load recipe database
        try:
            with open('data/recipes.json', 'r', encoding='utf-8') as f:
                recipes = json.load(f)
            
            # Simple matching algorithm
            best_match = None
            best_score = 0
            
            for recipe in recipes:
                recipe_ingredients = [ing.lower() for ing in recipe['ingredients']]
                user_ingredients = [ing.lower() for ing in ingredients]
                
                # Calculate match score
                matches = sum(1 for ing in user_ingredients if any(ing in recipe_ing for recipe_ing in recipe_ingredients))
                score = matches / len(recipe_ingredients) if recipe_ingredients else 0
                
                if score > best_score and score > 0.3:  # At least 30% match
                    best_score = score
                    best_match = recipe
            
            return best_match
            
        except Exception as e:
            logger.error(f"Error finding recipe: {e}")
            return None

# Global model instance
model_handler = None

def get_model_handler() -> RecipeModelHandler:
    """Get or create the global model handler instance."""
    global model_handler
    if model_handler is None:
        model_handler = RecipeModelHandler()
    return model_handler

def initialize_model():
    """Initialize the model for the API."""
    handler = get_model_handler()
    
    # Try to load fine-tuned model first
    if os.path.exists("./recipe_model"):
        success = handler.load_fine_tuned_model("./recipe_model")
        if success:
            return True
    
    # Fallback to base model
    return handler.load_model()

if __name__ == "__main__":
    # Test the model handler
    handler = RecipeModelHandler()
    
    if handler.load_model():
        print("Model loaded successfully")
        
        # Test generation
        test_prompt = "I have eggs and onions. What can I make?"
        response = handler.generate_response(test_prompt)
        print(f"Test response: {response}")
    else:
        print("Failed to load model")
