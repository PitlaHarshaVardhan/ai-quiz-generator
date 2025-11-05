# backend/main.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import SessionLocal, engine, Base
from sqlalchemy.orm import Session
from scraper import scrape_wikipedia_article as scrape_wikipedia

from llm_quiz_generator import generate_quiz_from_text
from crud import create_quiz, list_quizzes, get_quiz
import json
import models as m

# create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="DeepKlarity AI Wiki Quiz Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class GenerateRequest(BaseModel):
    url: str

# backend/main.py (inside generate_quiz endpoint)
@app.post("/generate_quiz", response_model=dict)
def generate_quiz(req: GenerateRequest, db: Session = Depends(get_db)):
    try:
        scraped = scrape_wikipedia(req.url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    title = scraped.get("title", "")
    cleaned = scraped.get("cleaned_text", "").strip()

    # <<< ADD THIS CHECK >>>
    if not cleaned or len(cleaned.split()) < 30:
        # return helpful error instead of calling LLM with empty content
        raise HTTPException(
            status_code=400,
            detail="Scraped article content is empty or too short to generate a quiz. Please verify the URL or try a different Wikipedia article."
        )

    try:
        generated = generate_quiz_from_text(req.url, title, cleaned)
        if not generated.get("quiz"):
            raise HTTPException(status_code=422, detail="LLM produced no quiz questions. Possibly the article content was insufficient. Try another URL or check server logs for raw LLM output.")
        print(f"✅ Generated quiz with {len(generated['quiz'])} questions.")
    except Exception as e:
        # better error handling: include a short hint and log details
        raise HTTPException(status_code=500, detail=f"LLM error: {e}")

    # persist to DB
    db_obj = create_quiz(db, req.url, title, scraped_content=scraped.get("raw_html"), full_quiz_data=generated)
    generated["id"] = db_obj.id
    print(generated)
    return generated


@app.get("/history")
def api_history(db: Session = Depends(get_db)):
    rows = list_quizzes(db)
    #print(f"Fetched {rows} quiz history entries.")
    output = []
    for r in rows:
        print(r)
        output.append({
            "id": r.id,
            "url": r.url,
            "title": r.title,
            "date_generated": r.date_generated.isoformat()
        })
    return output

@app.get("/quiz/{quiz_id}", response_model=dict)
def api_get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    r = get_quiz(db, quiz_id)
    if not r:
        raise HTTPException(status_code=404, detail="Quiz not found")
    try:
        data = json.loads(r.full_quiz_data)
    except Exception:
        data = {"error": "Could not parse stored JSON."}
    data["id"] = r.id
    data["url"] = r.url
    data["title"] = r.title
    return data
