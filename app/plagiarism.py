import os
import re
from difflib import SequenceMatcher
from typing import Dict, List, Tuple

from docx import Document
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ALLOWED_EXTENSIONS = {"txt", "pdf", "docx"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9À-ÿ .,;:!?'-]", "", text)
    return text.strip()


def extract_text(path: str) -> str:
    ext = path.rsplit(".", 1)[1].lower()
    if ext == "txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if ext == "pdf":
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if ext == "docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if len(p.strip()) > 25]


def compare_texts(new_text: str, old_text: str) -> Tuple[float, List[Dict[str, str]]]:
    new_clean = clean_text(new_text)
    old_clean = clean_text(old_text)
    if not new_clean or not old_clean:
        return 0.0, []

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words=None)
    matrix = vectorizer.fit_transform([new_clean, old_clean])
    score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)

    matches = []
    old_sentences = split_sentences(old_text)
    for sentence in split_sentences(new_text):
        best = (0.0, "")
        for old_sentence in old_sentences:
            ratio = SequenceMatcher(None, clean_text(sentence), clean_text(old_sentence)).ratio()
            if ratio > best[0]:
                best = (ratio, old_sentence)
        if best[0] >= 0.72:
            matches.append({
                "source": best[1],
                "submitted": sentence,
                "similarity": f"{best[0] * 100:.1f}%"
            })
        if len(matches) >= 8:
            break
    return round(score, 2), matches


def analyze_against_database(new_file_path: str, submissions_folder: str) -> List[Dict]:
    new_text = extract_text(new_file_path)
    results = []
    for filename in os.listdir(submissions_folder):
        path = os.path.join(submissions_folder, filename)
        if os.path.isfile(path) and allowed_file(filename) and os.path.abspath(path) != os.path.abspath(new_file_path):
            old_text = extract_text(path)
            score, matches = compare_texts(new_text, old_text)
            results.append({"filename": filename, "score": score, "matches": matches})
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
