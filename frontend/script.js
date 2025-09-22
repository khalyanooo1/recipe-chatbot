// Recipe Chatbot Frontend JavaScript

class RecipeChatbot {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8000/api';
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.loadingOverlay = document.getElementById('loadingOverlay');
        
        this.initializeEventListeners();
        this.checkApiHealth();
    }
    
    initializeEventListeners() {
        // Send button click
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        // Enter key press
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Quick action buttons
        document.querySelectorAll('.quick-action-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const ingredients = e.target.getAttribute('data-ingredients');
                this.messageInput.value = `I have ${ingredients}. What can I make?`;
                this.sendMessage();
            });
        });
        
        // Auto-resize input
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = this.messageInput.scrollHeight + 'px';
        });
    }
    
    async checkApiHealth() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/health`);
            const data = await response.json();
            
            if (data.model_initialized) {
                this.addBotMessage(" Model loaded and ready! How can I help you with recipes today?");
            } else {
                this.addBotMessage(" Model is still loading. Some features may not work properly yet.");
            }
        } catch (error) {
            console.error('Health check failed:', error);
            this.addBotMessage(" Unable to connect to the recipe service. Please check if the server is running.");
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;
        
        // Add user message to chat
        this.addUserMessage(message);
        
        // Clear input
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';
        
        // Disable send button and show loading
        this.sendButton.disabled = true;
        this.showLoading(true);
        
        try {
            const response = await this.callChatAPI(message);
            this.addBotMessage(response.response, response.recipe);
        } catch (error) {
            console.error('Error sending message:', error);
            this.addBotMessage("Sorry, I encountered an error. Please try again.");
        } finally {
            this.sendButton.disabled = false;
            this.showLoading(false);
        }
    }
    
    async callChatAPI(message) {
        const response = await fetch(`${this.apiBaseUrl}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }
    
    addUserMessage(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user-message';
        messageDiv.innerHTML = `
            <div class="message-content">
                <i class="fas fa-user"></i>
                <div class="message-text">
                    <p>${this.escapeHtml(message)}</p>
                </div>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    addBotMessage(message, recipe = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message';
        
        let messageContent = `<p>${this.escapeHtml(message)}</p>`;
        
        // Add recipe card if available
        if (recipe) {
            messageContent += this.createRecipeCard(recipe);
        }
        
        messageDiv.innerHTML = `
            <div class="message-content">
                <i class="fas fa-robot"></i>
                <div class="message-text">
                    ${messageContent}
                </div>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    createRecipeCard(recipe) {
        const ingredients = recipe.ingredients.map(ing => 
            `<span class="ingredient-tag">${this.escapeHtml(ing)}</span>`
        ).join('');
        
        const instructions = recipe.instructions.map((step, index) => 
            `<li>${this.escapeHtml(step)}</li>`
        ).join('');
        
        return `
            <div class="recipe-card">
                <h4>${this.escapeHtml(recipe.name)}</h4>
                <p><em>${this.escapeHtml(recipe.description)}</em></p>
                <div class="ingredients-list">
                    ${ingredients}
                </div>
                <h5>Instructions:</h5>
                <ol>${instructions}</ol>
            </div>
        `;
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    showLoading(show) {
        if (show) {
            this.loadingOverlay.classList.add('show');
        } else {
            this.loadingOverlay.classList.remove('show');
        }
    }
    
    // Utility method to get available ingredients
    async getAvailableIngredients() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/ingredients`);
            const data = await response.json();
            return data.ingredients;
        } catch (error) {
            console.error('Error fetching ingredients:', error);
            return [];
        }
    }
    
    // Method to suggest recipes based on ingredients
    async suggestRecipes(ingredients) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/recipe`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ingredients })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Error suggesting recipes:', error);
            return null;
        }
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new RecipeChatbot();
});

// Add some helpful utility functions
window.RecipeChatbotUtils = {
    // Format ingredients list for display
    formatIngredients: (ingredients) => {
        if (ingredients.length === 0) return '';
        if (ingredients.length === 1) return ingredients[0];
        if (ingredients.length === 2) return `${ingredients[0]} and ${ingredients[1]}`;
        return `${ingredients.slice(0, -1).join(', ')}, and ${ingredients[ingredients.length - 1]}`;
    },
    
    // Generate random cooking tips
    getRandomTip: () => {
        const tips = [
            "💡 Pro tip: Always taste your food while cooking and adjust seasoning as needed!",
            "💡 Pro tip: Let meat rest for a few minutes after cooking for juicier results!",
            "💡 Pro tip: Keep your knives sharp - it makes cooking safer and more enjoyable!",
            "💡 Pro tip: Mise en place - prepare all ingredients before you start cooking!",
            "💡 Pro tip: Don't be afraid to experiment with herbs and spices!"
        ];
        return tips[Math.floor(Math.random() * tips.length)];
    }
};
