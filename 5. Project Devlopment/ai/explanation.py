import os
from typing import Optional

_pipeline = None

def get_explanation_pipeline():
    """Lazily load the LaMini-Flan-T5 model to prevent blocking startup."""
    global _pipeline
    if _pipeline is None:
        try:
            import torch
            from transformers import pipeline
            device = 0 if torch.cuda.is_available() else -1
            print("Loading local LaMini-Flan-T5 model...")
            _pipeline = pipeline(
                "text2text-generation",
                model="MBZUAI/LaMini-Flan-T5-248M",
                device=device
            )
            print("LaMini-Flan-T5 model loaded successfully.")
        except Exception as e:
            print(f"Error loading LaMini-Flan-T5 model: {e}")
            raise RuntimeError(f"Could not load local LaMini-Flan-T5 model: {str(e)}")
    return _pipeline

def explain_concept(topic: str) -> str:
    """Explain a topic in simple, beginner-friendly terms using LaMini-Flan-T5."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    
    try:
        nlp = get_explanation_pipeline()
        prompt = f"Explain the topic of {topic} in simple, beginner-friendly educational terms. Avoid difficult vocabulary."
        
        # Run inference
        result = nlp(prompt, max_length=256, num_return_sequences=1, temperature=0.7, do_sample=True)
        explanation = result[0]['generated_text']
        return explanation.strip()
    except Exception as e:
        print(f"Error running local model: {e}. Falling back to Gemini...")
        # Fallback to Gemini 1.5 Flash if local Hugging Face model fails
        try:
            from ai.qa import get_gemini_model
            model = get_gemini_model("gemini-2.5-flash")
            prompt = f"Explain the topic of '{topic}' in extremely simple, beginner-friendly language, avoiding difficult vocabulary. Keep it short."
            response = model.generate_content(prompt)
            return f"(Local model failed; generated via Gemini Fallback)\n\n{response.text.strip()}"
        except Exception as fallback_e:
            raise RuntimeError(f"Explanation failed: {str(e)} and fallback also failed: {str(fallback_e)}")
