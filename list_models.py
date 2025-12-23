#!/usr/bin/env python3
"""List available Gemini models."""

import os
from dotenv import load_dotenv
from google import genai

# Load API key
env_path = ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("❌ GOOGLE_API_KEY not found in .env")
    exit(1)

print(f"🔑 API Key loaded: {api_key[:20]}...")
print()

# Initialize client
client = genai.Client(api_key=api_key)

# List models
print("📋 Available Gemini models:")
print()

try:
    models = client.models.list()
    for model in models:
        print(f"✓ {model.name}")
        if hasattr(model, 'display_name'):
            print(f"  Display: {model.display_name}")
        if hasattr(model, 'description'):
            print(f"  Description: {model.description[:100]}")
        print()
except Exception as e:
    print(f"❌ Error listing models: {e}")
