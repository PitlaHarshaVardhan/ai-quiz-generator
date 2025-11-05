# backend/llm_quiz_generator.py
import os
import json
import re
import ast
from typing import Any, Dict, Optional
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from models import QuizOutput

load_dotenv()

USE_OPENAI = os.getenv("USE_OPENAI", "false").lower() == "true"
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.15"))

# -------------------------
# Initialize Gemini / OpenAI
# -------------------------
LLM = None
try:
    if not USE_OPENAI:
        from langchain_google_genai import ChatGoogleGenerativeAI
        key = os.getenv("GEMINI_API_KEY")
        LLM = ChatGoogleGenerativeAI(model=GEMINI_MODEL, api_key=key, temperature=TEMPERATURE)
        print("✅ Using Google Gemini via langchain_google_genai:", GEMINI_MODEL)
    else:
        raise Exception("Using OpenAI fallback")
except Exception:
    from langchain_openai import ChatOpenAI
    key = os.getenv("OPENAI_API_KEY")
    LLM = ChatOpenAI(model=OPENAI_MODEL, api_key=key, temperature=TEMPERATURE)
    print("✅ Using OpenAI GPT as fallback")

# -------------------------
# Helper Functions
# -------------------------
def html_to_text(html: str) -> str:
    if not isinstance(html, str):
        return ""
    if "<" not in html:
        return html.strip()
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "table", "img", "sup", "noscript"]):
        tag.decompose()
    text = soup.get_text(" ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def clean_json_block(raw: str) -> str:
    """Clean markdown fences and decode escaped newlines properly."""
    if not isinstance(raw, str):
        raw = str(raw)
    # If wrapped as Gemini content='```json\n{...}\n```'
    match = re.search(r"```json(.*?)```", raw, flags=re.DOTALL)
    if match:
        raw = match.group(1)
    # remove leftover quotes and escaped newlines
    raw = raw.strip()
    raw = raw.replace("\\n", "\n")
    return raw

def tolerant_json_parse(text: str) -> Dict[str, Any]:
    """Try json.loads → literal_eval → repairs."""
    text = clean_json_block(text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    try:
        obj = ast.literal_eval(text)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    repaired = text.replace("'", '"')
    repaired = repaired.replace("True", "true").replace("False", "false").replace("None", "null")
    return json.loads(repaired)

# -------------------------
# Main
# -------------------------
def call_llm(prompt: str) -> str:
    """Always send string prompt and extract text safely."""
    try:
        resp = LLM.invoke(prompt) if hasattr(LLM, "invoke") else LLM(prompt)
        # Handle Gemini's output object with .content field
        if hasattr(resp, "content"):
            return resp.content
        return str(resp)
    except Exception as e:
        raise RuntimeError(f"LLM call failed: {e}")

def generate_quiz_from_text(url: str, title: str, article_text: str) -> Dict[str, Any]:
    cleaned_text = html_to_text(article_text)
    if len(cleaned_text) < 50:
        raise RuntimeError("Article too short to generate quiz.")

    PROMPT = f"""
You are an assistant that reads a Wikipedia article and generates a factual quiz in JSON.

Article:
{cleaned_text}

Return JSON only:
{{
  "url": "{url}",
  "title": "{title}",
  "summary": "2-3 sentence summary",
  "key_entities": {{
    "people": [...],
    "organizations": [...],
    "locations": [...]
  }},
  "sections": [...],
  "quiz": [
    {{
      "question": "...",
      "options": ["A", "B", "C", "D"],
      "answer": "...",
      "difficulty": "easy|medium|hard",
      "explanation": "...",
      "section": "..."
    }}
  ],
  "related_topics": [...]
}}
"""

    # Call LLM
    print("🧠 Generating quiz via Gemini...")
    raw = call_llm(PROMPT)

    # Log raw output
    print("----- RAW LLM OUTPUT START -----")
    print(str(raw)[:4000])
    print("----- RAW LLM OUTPUT END -----")

    # Parse response
        # Parse response
    try:
        parsed = tolerant_json_parse(str(raw))
        parsed.setdefault("url", url)
        parsed.setdefault("title", title)

        # -----------------------
        # Normalization fixes
        # -----------------------
        # 1) sections: some LLM outputs return [{'title': 'Intro', ...}, ...]
        #    but our Pydantic model expects List[str]. Extract sensible strings.
        sections_raw = parsed.get("sections", [])
        normalized_sections = []
        if isinstance(sections_raw, list):
            for item in sections_raw:
                if isinstance(item, str):
                    normalized_sections.append(item)
                elif isinstance(item, dict):
                    # prefer common keys
                    for k in ("title", "heading", "section", "name"):
                        if k in item and isinstance(item[k], str) and item[k].strip():
                            normalized_sections.append(item[k].strip())
                            break
                    else:
                        # fallback: try to pull first string value from dict
                        found = None
                        for v in item.values():
                            if isinstance(v, str) and v.strip():
                                found = v.strip()
                                break
                        if found:
                            normalized_sections.append(found)
                        else:
                            # last-resort: stringify the dict (short)
                            normalized_sections.append(json.dumps(item)[:200])
                else:
                    # unexpected type: stringify safely
                    normalized_sections.append(str(item))
        else:
            # if sections is a single string or other type, coerce to list
            if isinstance(sections_raw, str) and sections_raw.strip():
                normalized_sections = [sections_raw.strip()]
            else:
                normalized_sections = []

        parsed["sections"] = normalized_sections

        # 2) quiz.options: ensure each option is a string (sometimes LLM returns ints/objects)
        if "quiz" in parsed and isinstance(parsed["quiz"], list):
            for q in parsed["quiz"]:
                # make sure options exist and are a list of strings
                opts = q.get("options", [])
                new_opts = []
                if isinstance(opts, list):
                    for o in opts:
                        if isinstance(o, str):
                            new_opts.append(o)
                        else:
                            # coerce non-strings to string
                            try:
                                new_opts.append(str(o))
                            except Exception:
                                new_opts.append(json.dumps(o))
                # replace options with normalized list
                q["options"] = new_opts

                # normalize 'answer' to string if needed
                if "answer" in q and not isinstance(q["answer"], str):
                    try:
                        q["answer"] = str(q["answer"])
                    except Exception:
                        q["answer"] = json.dumps(q.get("answer"))

        # -----------------------
        # Validate & return
        # -----------------------
        if "quiz" not in parsed or not parsed["quiz"]:
            raise RuntimeError("Quiz list empty or missing.")
        validated = QuizOutput.parse_obj(parsed)
        return validated.dict()
    except Exception as e:
        raise RuntimeError(f"LLM output parsing failed: {e}")

