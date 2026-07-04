import os
from ai.qa import get_gemini_model

def get_learning_path(topic: str) -> str:
    """Generate a learning path recommendation using Gemini 1.5 Pro."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
        
    prompt = (
        f"Generate a complete learning roadmap for learning: {topic}.\n"
        f"Format the response using clear Markdown with emojis and nice spacing. The roadmap must include:\n"
        f"1. 🚀 Beginner Level\n"
        f"   - Core concepts to study\n"
        f"   - Estimated time commitment\n"
        f"   - Learning resources\n"
        f"   - Simple practice exercises\n\n"
        f"2. 📈 Intermediate Level\n"
        f"   - Deeper topics\n"
        f"   - Estimated time commitment\n"
        f"   - Recommended projects & resources\n"
        f"   - Intermediate practice exercises\n\n"
        f"3. 🔥 Advanced Level\n"
        f"   - Mastery topics\n"
        f"   - Estimated time commitment\n"
        f"   - Advanced resources\n"
        f"   - Mastery practice exercises\n\n"
        f"Include general learning tips and practical practice suggestions. Make it motivating and highly organized."
    )
    
    try:
        model = get_gemini_model()
        response = model.generate_content(prompt)
        if not response.text:
            raise RuntimeError("Gemini API returned an empty roadmap.")
        return response.text.strip()
    except Exception as e:
        # Fallback to flash
        try:
            model = get_gemini_model("gemini-2.5-flash")
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as inner_e:
            raise RuntimeError(f"Roadmap generation failed: {str(inner_e)} (Initial error: {str(e)})")
