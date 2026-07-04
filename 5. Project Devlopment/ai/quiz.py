import os
import json
import re
from typing import List, Dict, Any
from ai.qa import get_gemini_model

def clean_json_string(text: str) -> str:
    """Clean markdown json formatting blocks if present."""
    text = text.strip()
    # Remove markdown code blocks if the model wrapped the JSON
    if text.startswith("```"):
        # Remove opening ```json or ```
        text = re.sub(r"^```(?:json)?\n", "", text)
        # Remove closing ```
        text = re.sub(r"\n```$", "", text)
    return text.strip()

def generate_quiz(topic: str) -> List[Dict[str, Any]]:
    """Generate 5 multiple choice questions on a given topic using Gemini."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    
    prompt = (
        f"Generate five multiple choice questions for the topic: {topic}.\n"
        f"Each question must have exactly one correct answer.\n"
        f"Return ONLY a JSON array of objects with the following schema:\n"
        f"[\n"
        f"  {{\n"
        f"    \"question\": \"Question text here\",\n"
        f"    \"option_a\": \"Text for Option A\",\n"
        f"    \"option_b\": \"Text for Option B\",\n"
        f"    \"option_c\": \"Text for Option C\",\n"
        f"    \"option_d\": \"Text for Option D\",\n"
        f"    \"correct_answer\": \"A\" or \"B\" or \"C\" or \"D\"\n"
        f"  }}\n"
        f"]\n"
        f"Ensure there are exactly 5 items in the array. Do not include markdown code block formatting like ```json, just return the JSON string."
    )
    
    try:
        model = get_gemini_model()
        # Request JSON mode from the model
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        cleaned_text = clean_json_string(response.text)
        quiz_data = json.loads(cleaned_text)
        
        # Verify the structure is correct
        if not isinstance(quiz_data, list):
            raise ValueError("Output is not a JSON list")
            
        validated_quiz = []
        for item in quiz_data[:5]:  # Limit to 5
            validated_item = {
                "question": str(item.get("question", "")),
                "option_a": str(item.get("option_a", "")),
                "option_b": str(item.get("option_b", "")),
                "option_c": str(item.get("option_c", "")),
                "option_d": str(item.get("option_d", "")),
                "correct_answer": str(item.get("correct_answer", "A")).upper().strip()
            }
            # Fallback checks if fields are empty
            if not validated_item["question"]:
                continue
            validated_quiz.append(validated_item)
            
        if len(validated_quiz) == 0:
            raise ValueError("No valid questions parsed from model output.")
            
        return validated_quiz
        
    except Exception as e:
        # Fallback to flash and try to generate again
        try:
            model = get_gemini_model("gemini-2.5-flash")
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            cleaned_text = clean_json_string(response.text)
            quiz_data = json.loads(cleaned_text)
            
            validated_quiz = []
            for item in quiz_data[:5]:
                validated_item = {
                    "question": str(item.get("question", "")),
                    "option_a": str(item.get("option_a", "")),
                    "option_b": str(item.get("option_b", "")),
                    "option_c": str(item.get("option_c", "")),
                    "option_d": str(item.get("option_d", "")),
                    "correct_answer": str(item.get("correct_answer", "A")).upper().strip()
                }
                if validated_item["question"]:
                    validated_quiz.append(validated_item)
            return validated_quiz
        except Exception as inner_e:
            raise RuntimeError(f"Quiz generation failed: {str(inner_e)} (Initial error: {str(e)})")
