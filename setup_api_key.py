#!/usr/bin/env python3
"""
Simple script to set up OpenAI API key for Aurelic
"""

import os
import sys

def setup_api_key():
    print("🔑 Aurelic OpenAI API Key Setup")
    print("=" * 40)
    
    # Check if key is already set
    current_key = os.getenv("OPENAI_API_KEY", "")
    if current_key and not current_key.startswith("sk-proj-..."):
        print(f"✅ API key already configured: {current_key[:10]}...")
        return True
    
    print("❌ No valid OpenAI API key found.")
    print("\nTo get an OpenAI API key:")
    print("1. Go to https://platform.openai.com/api-keys")
    print("2. Sign in or create an account")
    print("3. Click 'Create new secret key'")
    print("4. Copy the key (starts with 'sk-')")
    
    print("\n" + "=" * 40)
    
    # Get API key from user
    api_key = input("Enter your OpenAI API key: ").strip()
    
    if not api_key:
        print("❌ No API key provided.")
        return False
    
    if not api_key.startswith("sk-"):
        print("❌ Invalid API key format. Should start with 'sk-'")
        return False
    
    # Test the API key
    print("🔍 Testing API key...")
    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        print("✅ API key is valid!")
        
        # Save to environment
        os.environ["OPENAI_API_KEY"] = api_key
        print(f"✅ API key saved: {api_key[:10]}...")
        
        # Create .env file
        with open(".env", "w") as f:
            f.write(f"OPENAI_API_KEY={api_key}\n")
        print("✅ API key saved to .env file")
        
        return True
        
    except Exception as e:
        print(f"❌ API key test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = setup_api_key()
    if success:
        print("\n🎉 Setup complete! You can now run the Aurelic app.")
        print("Run: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print("\n❌ Setup failed. Please try again.")
        sys.exit(1) 