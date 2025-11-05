# backend/models.py
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# class QuizDB(Base):
#     __tablename__ = "quizzes"
#     id = Column(Integer, primary_key=True, index=True)
#     url = Column(String, unique=True, nullable=False)
#     title = Column(String, nullable=True)
#     date_generated = Column(DateTime(timezone=True), server_default=func.now())
#     scraped_content = Column(Text, nullable=True)   # optional raw scraped text/HTML
#     full_quiz_data = Column(Text, nullable=False)   # JSON serialized string

# Pydantic schemas returned by API
class QuizQuestion(BaseModel):
    question: str
    options: List[str]
    answer: str
    difficulty: str
    explanation: Optional[str] = None
    section: Optional[str] = None

class QuizOutput(BaseModel):
    id: Optional[int] = None              # make optional with default None
    url: str
    title: Optional[str] = None
    summary: Optional[str] = None
    key_entities: Optional[Dict[str, List[str]]] = {"people": [], "organizations": [], "locations": []}
    sections: Optional[List[str]] = []
    quiz: List[QuizQuestion] = []         # default to empty list
    related_topics: Optional[List[str]] = []