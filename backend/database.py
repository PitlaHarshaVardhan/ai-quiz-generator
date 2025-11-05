# backend/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# backend/database.py

import os

DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://harsha:harsha123@localhost:5432/projectdatabase")

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


load_dotenv()

DB_URL = os.getenv("DATABASE_URL")  # e.g. postgres://user:pass@localhost:5432/quizdb

if DB_URL is None:
    # default to sqlite for quick local dev if DATABASE_URL not set
    DB_URL = "sqlite:///./quiz_history.db"

engine = create_engine(DB_URL, connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
