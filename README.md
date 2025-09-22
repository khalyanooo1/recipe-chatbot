# Recipe Chatbot with Local LLM

A complete recipe recommendation chatbot powered by a locally fine-tuned language model. The system suggests recipes based on available ingredients.

## Features

- Local LLM Integration: Uses a lightweight model running locally
- Recipe Fine-tuning: Model trained on custom recipe dataset
- FastAPI Backend: RESTful API for model inference
- Web Interface: Modern, responsive chatbot UI
- Ingredient-based Recommendations: Input ingredients to get recipe suggestions

## Quick Start

### Prerequisites

- Python 3.8 or higher
- 4GB+ RAM (8GB+ recommended for full ML model)
- Internet connection for initial setup

### Installation Options

#### Option 1: Quick Setup (Recommended)

For immediate testing with a lightweight rule-based system:

```bash
# Clone the repository
git clone <repository-url>
cd recipe-chatbot

# Run the lightweight setup
python start_lightweight.py
```

#### Option 2: Full Setup with ML Model

For the complete experience with fine-tuned language model:

```bash
# Clone the repository
git clone <repository-url>
cd recipe-chatbot

# Run the full setup
chmod +x setup.sh
./setup.sh
```

#### Option 3: Manual Setup

If you prefer manual control:

1. Install dependencies:

   ```bash
   # For lightweight version (faster, less resource-intensive)
   pip install -r requirements-lightweight.txt

   # OR for full ML version
   pip install -r requirements.txt
   ```

2. Prepare data:

   ```bash
   cd backend/data
   python prepare_data.py
   cd ../..
   ```

3. Start the server:

   ```bash
   python backend/main.py
   ```

4. Open the chatbot:
   - Navigate to `http://localhost:8000` in your browser
   - Start chatting with the recipe bot!

### Testing the System

Run the comprehensive test suite:

```bash
python test_system.py
```

## Usage

### Web Interface

1. Open `http://localhost:8000` in your browser
2. Type ingredients in the chat input (e.g., "I have eggs, onions, and tomatoes")
3. The bot will suggest appropriate recipes

### API Usage

Send POST requests to `http://localhost:8000/api/chat`:

````bash
curl -X POST "http://localhost:8000/api/chat" \
     -H "Content-Type: application/json" \


Response:

```json
{
  "response": "Here's a great recipe for Chicken Fried Rice...",
  "recipe": {
    "name": "Chicken Fried Rice",
    "ingredients": ["chicken", "rice", "vegetables", "soy sauce"],
    "instructions": ["Heat oil in pan", "Cook chicken", "Add rice", "Stir fry"]
  }
}
````

## Sample Inputs and Expected Outputs

### Input: "I have eggs, onions, and cheese"

Expected Output: Recipe for Cheese and Onion Omelette with detailed instructions

### Input: "What can I make with chicken and pasta?"

Expected Output: Chicken Alfredo or Chicken Pasta recipes with ingredients and steps

### Input: "I need a vegetarian dish with tomatoes and basil"

Expected Output: Caprese salad or Margherita pizza recipes

## Technical Details

### Two Operating Modes

1. Lightweight Model (Default)

   - Rule-based ingredient matching
   - No heavy ML dependencies
   - Fast startup and response
   - Works on any system with 4GB+ RAM
   - Uses pattern matching and recipe database

2. ML Model
   - Fine-tuned language model (DialoGPT-small)
   - More natural conversation flow
   - Uses LoRA (Low-Rank Adaptation) for efficient training
   - Automatically falls back to lightweight mode if resources are insufficient

### Architecture

- Backend: FastAPI with async support
- Frontend: Vanilla HTML/CSS/JavaScript
- Database: JSON-based recipe storage
- Model: Automatic fallback system (ML → Lightweight)

## Troubleshooting

### Common Issues

1. Out of Memory: Reduce batch size in fine_tuning.py
2. Model Not Found: Run python backend/fine_tuning.py first
3. Port Already in Use: Change port in `main.py` (line 45)

### Performance Tips

- Use GPU if available (automatically detected)
- Increase RAM for larger models
- Adjust model parameters in model_handler.py

## Development

### Adding New Recipes

1. Edit backend/data/recipes.json
2. Re-run fine-tuning: python backend/fine_tuning.py
3. Restart the server

### Customizing the Model

Modify parameters in backend/fine_tuning.py:

- learning_rate: Training speed
- num_epochs: Training duration
- batch_size: Memory usage

## License

MIT License - feel free to use and modify as needed.

project Reference screenshot!
![alt text](image.png)
