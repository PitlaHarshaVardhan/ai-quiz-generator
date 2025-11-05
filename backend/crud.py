# backend/crud.py
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
# before
# from models import Quiz  # your models.py Quiz class

# after
from model_db import Quiz

import json

def create_quiz(db: Session, url: str, title: str, scraped_content: str = None, full_quiz_data: dict = None):
    """
    Create a new quiz row. If a quiz for the URL already exists, return that instead of raising.
    full_quiz_data should be a dict; we'll store as JSON string.
    """
    # normalize/store JSON string
    if isinstance(full_quiz_data, dict):
        full_quiz_json = json.dumps(full_quiz_data)
    else:
        full_quiz_json = full_quiz_data
    #print(full_quiz_json)

    quiz = Quiz(url=url, title=title, scraped_content=scraped_content, full_quiz_data=full_quiz_json)
    db.add(quiz)
    #print(quiz)
    try:
        db.commit()
        db.refresh(quiz)
        return quiz
    except IntegrityError:
        db.rollback()
        # quiz with that URL already exists; fetch and return it
        existing = db.query(Quiz).filter(Quiz.url == url).first()
        return existing

def list_quizzes(db: Session, limit: int = 100):
    return db.query(Quiz).order_by(Quiz.date_generated.desc()).limit(limit).all()

def get_quiz(db: Session, quiz_id: int):
    return db.query(Quiz).filter(Quiz.id == quiz_id).first()
