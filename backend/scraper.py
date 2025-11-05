# backend/scraper.py
import requests
from bs4 import BeautifulSoup
import re
import logging

logging.basicConfig(level=logging.INFO)

def scrape_wikipedia_article(url: str) -> dict:
    """
    Fetches and parses a Wikipedia article to extract title, summary,
    sections, and cleaned article text.
    Returns a dict ready for quiz generation.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; DeepKlarityQuizBot/1.0)",
        "Accept-Language": "en-US,en;q=0.9",
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    html = response.text
    soup = BeautifulSoup(html, "html.parser")

    # --- Title ---
    title_tag = soup.find(id="firstHeading")
    title = title_tag.get_text(strip=True) if title_tag else "Untitled"

    # --- Locate content ---
    content_div = soup.find("div", {"id": "mw-content-text"})
    if not content_div:
        content_div = soup.find("div", {"class": "mw-parser-output"})
    if not content_div:
        raise ValueError("Could not locate Wikipedia article body — structure may have changed.")

    # --- Clean unwanted tags ---
    for sel in ["table", "sup", "style", "script", "span.mw-editsection"]:
        for t in content_div.select(sel):
            t.decompose()

    # --- Extract summary (first paragraph) ---
    paragraphs = content_div.find_all("p", recursive=False)
    summary = ""
    for p in paragraphs:
        txt = p.get_text(" ", strip=True)
        if len(txt) > 60:
            summary = re.sub(r"\[\d+\]", "", txt)
            break

    # --- Extract all paragraphs (cleaned) ---
    text_blocks = []
    for p in content_div.find_all("p"):
        txt = p.get_text(" ", strip=True)
        if txt:
            txt = re.sub(r"\[\d+\]", "", txt)
            text_blocks.append(txt)

    cleaned_text = "\n\n".join(text_blocks).strip()

    # --- Extract sections ---
    sections = []
    for h in content_div.find_all(re.compile("^h[1-6]$")):
        sec = h.get_text(" ", strip=True)
        if sec:
            sections.append(sec)

    # --- Check text length ---
    if len(cleaned_text) < 500:
        logging.warning("Article text too short (%d chars)", len(cleaned_text))
        raise ValueError(
            "Scraped article content is empty or too short to generate a quiz."
        )

    logging.info("✅ Scraped %s (%d chars)", title, len(cleaned_text))

    return {
        "title": title,
        "summary": summary,
        "sections": sections,
        "cleaned_text": cleaned_text,
    }
