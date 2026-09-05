"""
Resume <-> Job Description matching.

Approach: TF-IDF vectorization + cosine similarity.
- Fast, no model training/downloading needed (good for a 1-week project & free-tier deploys)
- Fully explainable in an interview: "I vectorize both texts, compute cosine
  similarity for the overall score, and set-difference the top keywords to
  find what's missing from the resume."
"""
import re
import io

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pypdf import PdfReader

# Generic/soft-skill filler words that are technically real words but not
# useful as "missing keywords" for a technical resume match (e.g. "good",
# "strong", "understanding"). Filtering these out makes the suggested
# keywords much more actionable and technical.
GENERIC_FILLER_WORDS = {
    "good", "strong", "understanding", "knowledge", "basic", "advanced",
    "experience", "experienced", "excellent", "ability", "skills", "skilled",
    "proficient", "familiar", "familiarity", "solid", "working", "years",
    "team", "environment", "role", "candidate", "candidates", "looking",
    "required", "requirements", "preferred", "plus", "responsibilities",
    "responsible", "including", "etc", "various", "different", "new",
    "join", "opportunity", "growth", "write", "written", "communication",
    "problem", "problems", "solving", "detail", "oriented", "self",
    "motivated", "passionate", "collaborate", "collaborative", "minimum",
}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract plain text from a PDF's bytes (e.g. an uploaded resume file)."""
    reader = PdfReader(io.BytesIO(file_bytes))
    text_parts = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(text_parts)


def _clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def compute_match(resume_text: str, job_description: str, top_n_missing: int = 10):
    """Returns (match_score 0-100, list of missing keywords)."""
    resume_clean = _clean(resume_text)
    jd_clean = _clean(job_description)

    vectorizer = TfidfVectorizer(stop_words="english", max_features=500)
    tfidf_matrix = vectorizer.fit_transform([resume_clean, jd_clean])

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    match_score = round(float(similarity) * 100, 2)

    # Missing keywords: terms with meaningful TF-IDF weight in the JD but absent from resume,
    # excluding generic filler words so the list stays technical/actionable.
    feature_names = vectorizer.get_feature_names_out()
    jd_vector = tfidf_matrix[1].toarray()[0]
    resume_words = set(resume_clean.split())

    jd_terms_ranked = sorted(
        zip(feature_names, jd_vector), key=lambda x: x[1], reverse=True
    )
    missing = [
        term for term, weight in jd_terms_ranked
        if weight > 0 and term not in resume_words and term not in GENERIC_FILLER_WORDS
        and len(term) > 2  # drop stray short tokens
    ]

    return match_score, missing[:top_n_missing]
