# 🧠 AI Quiz Generator

An AI-powered web application that automatically generates quizzes from **Wikipedia articles** using **Google Gemini** (or OpenAI fallback).  
Built with **FastAPI (Python)** for the backend and **React.js** for the frontend.

---

## 🌐 Live Demo

🎯 **Try the App Here:**  
👉 [https://ai-quiz-generator-ten-delta.vercel.app/](https://ai-quiz-generator-ten-delta.vercel.app/)

🎥 **Demo Video:**  
📺 [Watch on Google Drive](https://drive.google.com/file/d/1WmZIoLPQxd6ZvsSCo6mMFynyeN_jWDLU/view?usp=sharing)

---

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-------------|
| **Frontend** | React.js, Axios, TailwindCSS |
| **Backend** | FastAPI, Uvicorn |
| **AI Engine** | Google Gemini (via LangChain) |
| **Database** | PostgreSQL / SQLite |
| **Deployment** | Vercel (Frontend), Render (Backend) |

---

## 🚀 Features

✅ Enter any **Wikipedia article link** → get a dynamic quiz  
✅ Each question shows **4 options**, immediate **feedback + explanation**  
✅ **Persistent history** of generated quizzes  
✅ **FastAPI REST API** with clean JSON schema  
✅ **Google Gemini LLM integration** for smart question generation  
✅ Works seamlessly across mobile & desktop  

---

## 📁 Project Structure

ai-quiz-generator/
│
├── backend/
│ ├── main.py # FastAPI entrypoint
│ ├── crud.py # Database operations
│ ├── llm_quiz_generator.py# Gemini/OpenAI LLM handler
│ ├── scraper.py # Wikipedia text extractor
│ ├── models_db.py # SQLAlchemy Quiz model
│ ├── database.py # DB engine & session
│ ├── requirements.txt # Python dependencies
│
├── frontend/
│ ├── src/
│ │ ├── components/ # React UI components
│ │ ├── tabs/ # Generate Quiz tab
│ │ ├── services/api.js # API communication
│ └── package.json # Frontend dependencies
│
└── README.md


---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/yourusername/ai-quiz-generator.git
cd ai-quiz-generator


cd backend
python -m venv venv
venv\Scripts\activate     # On Windows
# or
source venv/bin/activate  # On Mac/Linux

pip install -r requirements.txt


Create .env file in /backend
DATABASE_URL=sqlite:///./quiz_history.db
GEMINI_API_KEY=your_gemini_api_key_here
USE_OPENAI=false
GEMINI_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.15

Run FastAPI server
uvicorn main:app --reload --port 8000


✅ Visit API Docs → http://127.0.0.1:8000/docs

3️⃣ Frontend Setup (React)
cd ../frontend
npm install
npm run dev


Then open:
👉 http://localhost:5173/
 (or whichever port is shown)

If you deployed your backend, update the API base URL in /frontend/src/services/api.js:

export const API_BASE = "https://your-backend-url.onrender.com";

☁️ Deployment
🔹 Frontend: Vercel

Go to https://vercel.com

Import this repo → set root directory as /frontend

Set environment variable:

VITE_API_BASE_URL=https://your-backend-url.onrender.com


Click Deploy

🔹 Backend: Render

Create new Web Service → connect GitHub repo

Root directory: backend

Add build command:

pip install -r backend/requirements.txt


Start command:

uvicorn main:app --host 0.0.0.0 --port 10000


Add environment variables:

GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname
GEMINI_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.15


Your deployed backend will look like:

https://ai-quiz-backend.onrender.com

🧠 How It Works

User submits a Wikipedia URL

Backend scrapes & cleans the article text

Gemini LLM processes the content → returns structured JSON quiz

FastAPI stores quiz data in database

React frontend displays quiz one question at a time with:

✅ Instant correct/incorrect feedback

📘 Explanation for each answer

🧾 Final score summary
