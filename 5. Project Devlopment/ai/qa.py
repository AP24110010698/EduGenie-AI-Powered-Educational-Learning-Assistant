import os
import google.generativeai as genai
from typing import Optional

def get_gemini_model(model_name: str = "gemini-2.5-pro") -> genai.GenerativeModel:
    """Configure and retrieve the Gemini API GenerativeModel instance."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError("Google Gemini API Key is not set. Please provide a valid key in the .env file.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)

def ask_question(question: str) -> str:
    """Ask an educational question using the Gemini 2.5 Pro model."""
    if not question.strip():
        raise ValueError("Question cannot be empty.")
    
    try:
        model = get_gemini_model()
        prompt = f"Answer the following educational question accurately.\nKeep the explanation concise.\nQuestion:\n{question}"
        response = model.generate_content(prompt)
        if not response.text:
            raise RuntimeError("Gemini API returned an empty response.")
        return response.text.strip()
    except Exception as e:
        # Fallback to flash if pro is unavailable or fails due to quota
        try:
            model = get_gemini_model("gemini-2.5-flash")
            prompt = f"Answer the following educational question accurately.\nKeep the explanation concise.\nQuestion:\n{question}"
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as inner_e:
            raise RuntimeError(f"Gemini API Error: {str(inner_e)} (Initial error: {str(e)})")
