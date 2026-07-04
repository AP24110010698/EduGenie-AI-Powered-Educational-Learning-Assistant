import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

def ensure_data_dir():
    """Ensure the data directory exists."""
    os.makedirs(DATA_DIR, exist_ok=True)

def load_json_file(filename: str, default_val: Any = None) -> Any:
    """Load content from a JSON file, creating it with a default value if it doesn't exist."""
    ensure_data_dir()
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        save_json_file(filename, default_val if default_val is not None else [])
        return default_val if default_val is not None else []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default_val if default_val is not None else []

def save_json_file(filename: str, data: Any):
    """Save content to a JSON file."""
    ensure_data_dir()
    filepath = os.path.join(DATA_DIR, filename)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except IOError as e:
        print(f"Error saving to {filepath}: {e}")

def log_to_history(module: str, query: str, response: Any):
    """Log an interaction to history.json."""
    history = load_json_file("history.json", [])
    log_entry = {
        "module": module,
        "query": query,
        "response": response,
        "time": datetime.now().isoformat()
    }
    history.append(log_entry)
    save_json_file("history.json", history)
    return log_entry

# Helper methods for ER diagram entities in JSON tables
def create_user(name: str, email: str, password: str) -> Dict[str, Any]:
    """Create a new user entry in users.json."""
    users = load_json_file("users.json", [])
    user_id = str(uuid.uuid4())
    user_data = {
        "UserID": user_id,
        "Name": name,
        "Email": email,
        "Password": password  # In production, hash this. Kept simple for local/edu demo.
    }
    users.append(user_data)
    save_json_file("users.json", users)
    return user_data

def get_users() -> List[Dict[str, Any]]:
    """Retrieve all users."""
    return load_json_file("users.json", [])

def add_user_query(user_id: str, query_type: str, query_text: str) -> Dict[str, Any]:
    """Add a query entry in queries.json."""
    queries = load_json_file("queries.json", [])
    query_id = str(uuid.uuid4())
    query_data = {
        "QueryID": query_id,
        "UserID": user_id,
        "QueryType": query_type,
        "QueryText": query_text,
        "Timestamp": datetime.now().isoformat()
    }
    queries.append(query_data)
    save_json_file("queries.json", queries)
    return query_data

def add_ai_response(query_id: str, response_text: str) -> Dict[str, Any]:
    """Add an AI response entry in responses.json."""
    responses = load_json_file("responses.json", [])
    response_id = str(uuid.uuid4())
    response_data = {
        "ResponseID": response_id,
        "QueryID": query_id,
        "ResponseText": response_text
    }
    responses.append(response_data)
    save_json_file("responses.json", responses)
    return response_data

def add_quiz_record(query_id: str, question: str, options: List[str], correct_option: str) -> Dict[str, Any]:
    """Add a generated quiz question in quizzes.json."""
    quizzes = load_json_file("quizzes.json", [])
    quiz_id = str(uuid.uuid4())
    quiz_data = {
        "QuizID": quiz_id,
        "QueryID": query_id,
        "Question": question,
        "Options": options,
        "CorrectOption": correct_option
    }
    quizzes.append(quiz_data)
    save_json_file("quizzes.json", quizzes)
    return quiz_data

def add_summary_record(query_id: str, original_text: str, summary_text: str) -> Dict[str, Any]:
    """Add a summary record in summaries.json."""
    summaries = load_json_file("summaries.json", [])
    summary_id = str(uuid.uuid4())
    summary_data = {
        "SummaryID": summary_id,
        "QueryID": query_id,
        "OriginalText": original_text,
        "SummaryText": summary_text
    }
    summaries.append(summary_data)
    save_json_file("summaries.json", summaries)
    return summary_data

def add_learning_path_record(query_id: str, topic: str, level: str, recommended_topics: List[str]) -> Dict[str, Any]:
    """Add a learning path record in learning_paths.json."""
    paths = load_json_file("learning_paths.json", [])
    path_id = str(uuid.uuid4())
    path_data = {
        "PathID": path_id,
        "QueryID": query_id,
        "Topic": topic,
        "Level": level,
        "RecommendedTopics": recommended_topics
    }
    paths.append(path_data)
    save_json_file("learning_paths.json", paths)
    return path_data

def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve user details by UserID."""
    users = load_json_file("users.json", [])
    for u in users:
        if u["UserID"] == user_id:
            return {
                "UserID": u["UserID"],
                "Name": u["Name"],
                "Email": u["Email"]
            }
    return None

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Retrieve user details by Email."""
    users = load_json_file("users.json", [])
    email_clean = email.strip().lower()
    for u in users:
        if u["Email"].strip().lower() == email_clean:
            return u
    return None

def verify_user_credentials(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Verify user credentials and return user details (excluding password) if valid."""
    user = get_user_by_email(email)
    if user and user["Password"] == password:
        return {
            "UserID": user["UserID"],
            "Name": user["Name"],
            "Email": user["Email"]
        }
    return None

