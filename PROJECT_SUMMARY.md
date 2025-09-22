Project Overview

This project delivers a local LLM-powered chatbot that recommends recipes based on ingredients the user provides. It can run in two modes: a fine-tuned DialoGPT-small model for richer conversations, or a lightweight rule-based system for lower-resource environments. The system automatically detects available resources and switches modes as needed.

Key Deliverables Completed

1. Server Setup

Local LLM integration using DialoGPT-small

Lightweight fallback option for minimal systems

Automatic switching between model and fallback modes

Resource detection to choose the best option automatically

2. Fine-Tuning

Built a custom dataset of 10 recipes with full details

Automated data preparation for training

Fine-tuned with LoRA for efficiency

Expanded training set to 134 examples with ingredient variations

3. API Integration

FastAPI backend with clear endpoints

JSON-based responses for structured output

Health check and monitoring endpoints

Strong error handling and graceful fallbacks

4. Chatbot Development

Responsive web interface with a clean design

Real-time interactive chat flow

Recipe display with clear formatting for steps and ingredients

Quick action buttons for common ingredient sets

Architecture
Frontend (HTML/CSS/JS) <—> FastAPI Backend <—> Model Layer (LLM / Rule-based)
|
▼
Recipe Data (JSON)

Features Implemented
Core Functionality

Ingredient-based recipe search

Natural language understanding of ingredient input

Confidence-based recipe matching

Multiple suggestions for variety

User Experience

Works smoothly on both desktop and mobile

Real-time responses with typing indicators

Recipes displayed in clean, card-style format

One-click test actions with common ingredient combos

Technical Features

Dual mode: ML model or lightweight fallback

Automatic resource optimization

Full test suite with 12 successful test cases

Strong error recovery and logging

📊 Test Results

All 12 test cases passed, including:

Health checks

Web interface loading

Ingredient and recipe endpoints

Chat and recipe search with multiple combinations

Sample Inputs and Outputs

Input: “I have eggs and onions. What can I make?”
Output: Scrambled Eggs with Onions, plus alternatives like Cheese and Onion Omelette.

Input: “What can I cook with chicken and rice?”
Output: Chicken Fried Rice, with step-by-step instructions and related suggestions.

Input: “I need a vegetarian dish with tomatoes and basil.”
Output: Margherita Pizza, with Caprese Salad as an alternative.

Technical Implementation
Backend (FastAPI)

Manages ML and fallback models

Automated recipe dataset preparation

Six main API endpoints

Detailed error logging and handling

Frontend (Vanilla Web)

Simple, modern, responsive design

Interactive JavaScript chat interface

Recipes shown with ingredients and steps

Smooth user experience with loading states
