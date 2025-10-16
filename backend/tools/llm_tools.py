import os
from openai import OpenAI

def call_llm(prompt, model="gpt-4-turbo-preview"):
    """Call LLM (OpenAI)"""
    
    # Get API key from environment (already loaded by app.py)
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found. Make sure .env file is loaded.")
    
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1000
        )
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Error calling OpenAI: {str(e)}"