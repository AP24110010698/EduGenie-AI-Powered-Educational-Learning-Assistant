import os
import json
import re
from typing import List, Dict, Any
from ai.qa import get_gemini_model
from ai.quiz import clean_json_string

def generate_brainstorm_ideas(topic: str) -> List[Dict[str, Any]]:
    """Generate 6 brainstorming ideas on a topic using Gemini."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    
    prompt = (
        f"Generate six creative, diverse brainstorming ideas for a project on the topic: '{topic}'.\n"
        f"For each idea, assign a realistic team member name (like Aarav, Priya, Rohan, Sneha, Vikram, etc.), "
        f"a concise but specific idea/suggestion, an appropriate category (e.g. IoT, Sensors, Civil, Safety, UX, Data), "
        f"and a group number from 1 to 3 to classify the ideas.\n"
        f"Return ONLY a JSON array of objects with the exact schema:\n"
        f"[\n"
        f"  {{\n"
        f"    \"team_member\": \"Team Member Name\",\n"
        f"    \"idea\": \"Idea description\",\n"
        f"    \"category\": \"Category name\",\n"
        f"    \"group_no\": 1\n"
        f"  }}\n"
        f"]\n"
        f"Ensure there are exactly 6 items in the array. Return raw JSON text only."
    )
    
    try:
        model = get_gemini_model()
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        cleaned_text = clean_json_string(response.text)
        ideas = json.loads(cleaned_text)
        
        if not isinstance(ideas, list):
            raise ValueError("Output is not a JSON list")
            
        validated_ideas = []
        for i, item in enumerate(ideas[:6]):
            validated_ideas.append({
                "s_no": i + 1,
                "team_member": str(item.get("team_member", "")).strip(),
                "idea": str(item.get("idea", "")).strip(),
                "category": str(item.get("category", "")).strip(),
                "group_no": int(item.get("group_no", (i % 3) + 1))
            })
        return validated_ideas
        
    except Exception as e:
        # Fallback to flash
        try:
            model = get_gemini_model("gemini-2.5-flash")
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            cleaned_text = clean_json_string(response.text)
            ideas = json.loads(cleaned_text)
            validated_ideas = []
            for i, item in enumerate(ideas[:6]):
                validated_ideas.append({
                    "s_no": i + 1,
                    "team_member": str(item.get("team_member", "")).strip(),
                    "idea": str(item.get("idea", "")).strip(),
                    "category": str(item.get("category", "")).strip(),
                    "group_no": int(item.get("group_no", (i % 3) + 1))
                })
            return validated_ideas
        except Exception as inner_e:
            raise RuntimeError(f"Brainstorm generation failed: {str(inner_e)} (Initial error: {str(e)})")

def prioritize_brainstorm_ideas(ideas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Synthesize, prioritize and filter brainstorm ideas grouped by group_no using Gemini."""
    if not ideas:
        raise ValueError("Ideas list cannot be empty.")
        
    ideas_summary = json.dumps(ideas, indent=2)
    
    prompt = (
        f"Review the following brainstormed ideas from Step 1:\n"
        f"{ideas_summary}\n\n"
        f"Synthesize and group these ideas into exactly 3 unified project concepts (Group 1, Group 2, Group 3).\n"
        f"For each Group Number (1, 2, and 3), define a single 'Final Idea' that combines or highlights the best suggestions in that group.\n"
        f"Rate each of the 3 groups on:\n"
        f"- Feasibility: High, Medium, or Low\n"
        f"- Importance: High, Medium, or Low\n"
        f"- Priority: High, Medium, or Low (High Feasibility + High Importance should generally be High, etc.)\n"
        f"- Selected: 'Yes' for the single best overall group, and 'No' for the other two.\n"
        f"Return ONLY a JSON array of objects with the exact schema:\n"
        f"[\n"
        f"  {{\n"
        f"    \"group_no\": 1,\n"
        f"    \"final_idea\": \"Description of the synthesized final idea\",\n"
        f"    \"feasibility\": \"High\" or \"Medium\" or \"Low\",\n"
        f"    \"importance\": \"High\" or \"Medium\" or \"Low\",\n"
        f"    \"priority\": \"High\" or \"Medium\" or \"Low\",\n"
        f"    \"selected\": \"Yes\" or \"No\"\n"
        f"  }}\n"
        f"]\n"
        f"Ensure there are exactly 3 items in the array, one for each group number (1, 2, and 3). Return raw JSON text only."
    )
    
    try:
        model = get_gemini_model()
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        cleaned_text = clean_json_string(response.text)
        priorities = json.loads(cleaned_text)
        
        if not isinstance(priorities, list):
            raise ValueError("Output is not a JSON list")
            
        validated_priorities = []
        for item in priorities[:3]:
            validated_priorities.append({
                "group_no": int(item.get("group_no", 1)),
                "final_idea": str(item.get("final_idea", "")).strip(),
                "feasibility": str(item.get("feasibility", "Medium")).strip(),
                "importance": str(item.get("importance", "Medium")).strip(),
                "priority": str(item.get("priority", "Medium")).strip(),
                "selected": str(item.get("selected", "No")).strip()
            })
        return validated_priorities
        
    except Exception as e:
        # Fallback to flash
        try:
            model = get_gemini_model("gemini-2.5-flash")
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            cleaned_text = clean_json_string(response.text)
            priorities = json.loads(cleaned_text)
            validated_priorities = []
            for item in priorities[:3]:
                validated_priorities.append({
                    "group_no": int(item.get("group_no", 1)),
                    "final_idea": str(item.get("final_idea", "")).strip(),
                    "feasibility": str(item.get("feasibility", "Medium")).strip(),
                    "importance": str(item.get("importance", "Medium")).strip(),
                    "priority": str(item.get("priority", "Medium")).strip(),
                    "selected": str(item.get("selected", "No")).strip()
                })
            return validated_priorities
        except Exception as inner_e:
            raise RuntimeError(f"Idea prioritization failed: {str(inner_e)} (Initial error: {str(e)})")
