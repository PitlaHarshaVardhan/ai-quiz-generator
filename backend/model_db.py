# backend/models_db.py
from sqlalchemy import Column, Integer, String, Text, DateTime, func
from database import Base

class Quiz(Base):
    __tablename__ = "quizzes"
    __table_args__ = {"extend_existing": True}  # allow reloading / avoid duplicate-definition errors during dev

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True, nullable=False)
    title = Column(String)
    scraped_content = Column(Text)
    full_quiz_data = Column(Text, nullable=False)
    date_generated = Column(DateTime(timezone=True), server_default=func.now())
