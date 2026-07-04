import os
from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables from absolute path
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path, override=True)
print("Startup Config: GEMINI_API_KEY is", "SET (prefix: " + os.getenv("GEMINI_API_KEY")[:5] + ")" if os.getenv("GEMINI_API_KEY") else "NOT SET")

# Import AI modules
from ai.qa import ask_question
from ai.explanation import explain_concept
from ai.quiz import generate_quiz
from ai.summary import summarize_text
from ai.recommendation import get_learning_path

# Import Database / Helper utilities
import utils.helper as db

app = FastAPI(title="EduGenie - AI Powered Educational Learning Assistant")

# Ensure static and templates exist
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "templates"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

# Mount static files and templates
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Define a default guest user on startup if users.json is empty
DEFAULT_USER_ID = "guest-learner-id"
try:
    users = db.get_users()
    if not users:
        db.create_user("Guest Learner", "guest@edugenie.com", "password123")
        # Update default user ID to the newly created one
        users = db.get_users()
    DEFAULT_USER_ID = users[0]["UserID"]
except Exception as e:
    print(f"Error initializing default user: {e}")

# Request Models
class QuestionRequest(BaseModel):
    question: str

class ExplainRequest(BaseModel):
    topic: str

class SummarizeRequest(BaseModel):
    text: str

class QuizRequest(BaseModel):
    topic: str

class RecommendRequest(BaseModel):
    topic: str

# Endpoints

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the index.html page."""
    # Load recent logs from history to display
    try:
        history = db.load_json_file("history.json", [])
        # Get last 5 interactions
        recent_history = history[-5:] if history else []
    except Exception:
        recent_history = []
    return templates.TemplateResponse(request=request, name="index.html", context={"history": recent_history})

@app.post("/ask")
async def ask_endpoint(payload: QuestionRequest):
    """Answer educational questions."""
    q_text = payload.question.strip()
    if not q_text:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    
    try:
        # 1. Log query database record
        q_record = db.add_user_query(DEFAULT_USER_ID, "QA", q_text)
        
        # 2. Get response from AI
        answer = ask_question(q_text)
        
        # 3. Log response database record
        db.add_ai_response(q_record["QueryID"], answer)
        
        # 4. Log to flat history.json
        db.log_to_history("QA", q_text, answer)
        
        return {"status": "success", "response": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/explain")
async def explain_endpoint(payload: ExplainRequest):
    """Explain educational concepts using LaMini-Flan-T5."""
    topic = payload.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")
    
    try:
        q_record = db.add_user_query(DEFAULT_USER_ID, "Explanation", topic)
        explanation = explain_concept(topic)
        db.add_ai_response(q_record["QueryID"], explanation)
        db.log_to_history("Explanation", topic, explanation)
        return {"status": "success", "response": explanation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/summarize")
async def summarize_endpoint(payload: SummarizeRequest):
    """Summarize educational paragraphs."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    
    try:
        q_record = db.add_user_query(DEFAULT_USER_ID, "Summarization", text[:100] + "...")
        summary = summarize_text(text)
        
        # Log ER entity SUMMARY
        db.add_summary_record(q_record["QueryID"], text, summary)
        db.add_ai_response(q_record["QueryID"], summary)
        db.log_to_history("Summarizer", text[:100] + "...", summary)
        
        return {"status": "success", "response": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/quiz")
async def quiz_endpoint(payload: QuizRequest):
    """Generate interactive multiple choice quizzes."""
    topic = payload.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")
    
    try:
        q_record = db.add_user_query(DEFAULT_USER_ID, "Quiz", topic)
        quiz_questions = generate_quiz(topic)
        
        # Log ER entity QUIZ (each question generated)
        for q in quiz_questions:
            options = [q["option_a"], q["option_b"], q["option_c"], q["option_d"]]
            db.add_quiz_record(q_record["QueryID"], q["question"], options, q["correct_answer"])
            
        db.add_ai_response(q_record["QueryID"], f"Generated {len(quiz_questions)} quiz questions.")
        db.log_to_history("Quiz", topic, quiz_questions)
        
        return {"status": "success", "response": quiz_questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recommend")
async def recommend_endpoint(payload: RecommendRequest):
    """Generate educational learning paths."""
    topic = payload.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")
    
    try:
        q_record = db.add_user_query(DEFAULT_USER_ID, "Recommendation", topic)
        roadmap = get_learning_path(topic)
        
        # Log ER entity LEARNING_PATH
        db.add_learning_path_record(q_record["QueryID"], topic, "Multi-Level", [topic])
        db.add_ai_response(q_record["QueryID"], roadmap)
        db.log_to_history("Recommendation", topic, roadmap)
        
        return {"status": "success", "response": roadmap}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def get_history_endpoint():
    """Retrieve full history log."""
    try:
        return db.load_json_file("history.json", [])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
