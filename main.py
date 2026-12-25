import os
import sqlite3
import time
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()

app = FastAPI()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),
)

DB_NAME = "study.db"

def init_db():
    with sqlite3.connect(DB_NAME) as db:
        db.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, session_id TEXT, role TEXT, text TEXT)")

init_db()

def save_message(session_id, role, text):
    with sqlite3.connect(DB_NAME) as db: 
        db.execute("INSERT INTO messages (session_id, role, text) VALUES (?, ?, ?)", (session_id, role, text))

def load_history(session_id):
    with sqlite3.connect(DB_NAME) as db:
        return db.execute("SELECT role, text FROM messages WHERE session_id = ? ORDER BY id", (session_id,)).fetchall()

SYSTEM_PROMPT = "You are a friendly study helper. Explain things simply, give a short example, and end with one question to check understanding."

def ask_ai(session_id, text):
    history = []
    for role, message in load_history(session_id):
        history.append(types.Content(role=role, parts=[types.Part(text=message)]))
    history.append(types.Content(role="user", parts=[types.Part(text=text)]))
    response = None
    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=history,
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
            )
            break
        except Exception as e:
            print("AI error, attempt", attempt + 1, ":", e)
            time.sleep(2)

    if response is None:
        raise Exception("AI failed after retries")

    save_message(session_id, "user", text)
    save_message(session_id, "model", response.text)
    return response.text

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(min_length=8, max_length=64)

@app.post("/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    try:
        reply = ask_ai(request.session_id, request.message)
    except Exception as e:
        print ("AI error:", e)
        raise HTTPException(status_code=502, detail="The AI is slow or busy. Try again.")
    return {"reply": reply}
        
@app.get("/")
def home():
    return FileResponse("index.html")