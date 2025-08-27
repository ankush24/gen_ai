#!/usr/bin/env python
"""
Simple script to test if your OpenAI API key is working.
Run this to verify your API key is valid.
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_openai_key():
    """Test if OpenAI API key is working"""
    
    # Get API key from .env file
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("❌ No API key found in .env file")
        return False
    
    print(f"🔑 API Key found: {api_key[:10]}...{api_key[-4:]}")
    
    # Test API key by calling OpenAI models endpoint
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    try:
        print("🧪 Testing API key...")
        response = requests.get('https://api.openai.com/v1/models', headers=headers)
        
        if response.status_code == 200:
            print("✅ API key is working!")
            models = response.json()
            print(f"📊 Available models: {len(models.get('data', []))}")
            
            # Show first few models
            for model in models.get('data', [])[:3]:
                print(f"  - {model.get('id', 'Unknown')}")
            
            return True
            
        else:
            print(f"❌ API key failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

if __name__ == "__main__":
    print("🚀 OpenAI API Key Test")
    print("=" * 40)
    
    success = test_openai_key()
    
    if success:
        print("\n🎉 Your OpenAI API key is working!")
    else:
        print("\n🚨 Your OpenAI API key needs to be fixed!")
        print("Go to: https://platform.openai.com/api-keys")
