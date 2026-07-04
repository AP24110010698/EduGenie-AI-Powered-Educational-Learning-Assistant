import os
from ai.qa import get_gemini_model

def summarize_text(paragraph: str) -> str:
    """Summarize educational text in simple language using Gemini 1.5 Pro."""
    if not paragraph.strip():
        raise ValueError("Text to summarize cannot be empty.")
        
    prompt = (
        f"Summarize the following educational paragraph in simple language.\n"
        f"Paragraph:\n{paragraph}"
    )
    
    try:
        model = get_gemini_model()
        response = model.generate_content(prompt)
        if not response.text:
            raise RuntimeError("Gemini API returned an empty summary.")
        return response.text.strip()
    except Exception as e:
        # Fallback to flash
        try:
            model = get_gemini_model("gemini-2.5-flash")
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as inner_e:
            raise RuntimeError(f"Summarization failed: {str(inner_e)} (Initial error: {str(e)})")
