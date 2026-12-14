"""
Matcher & Evaluation Engine:
Stage 1: Zero-cost Python regex pre-filtering (unambiguous disqualifiers only).
Stage 2: Claude Haiku semantic & Boolean (AND/OR) evaluation against candidate CV.
"""
import json
import os
import re
from anthropic import Anthropic
from dotenv import load_dotenv
from config import USER_PROFILE

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
client = (
    Anthropic(
        api_key=api_key,
        timeout=15.0,
        max_retries=1,
        default_headers={"Accept-Encoding": "identity"},
    )
    if api_key
    else None
)
MODEL_NAME = "claude-haiku-5-5"

# Unambiguous disqualifiers safe to reject before calling Claude (no OR-ambiguity)
HARD_REGEX_BLOCKLIST = (
    "werkstudent",
    "working student",
    "studentische hilfskraft",
    "abschlussarbeit",
    "afstudeerstage",
    "afstudeeropdracht",
    "meewerkstage",
    "pflichtpraktikum",
    "master thesis",
    "bachelor thesis",
    "graduation project",
    "postdoc",
)


def _score_with_claude(title, company, location, description, base_score):
    """Uses Claude Haiku with explicit Boolean AND/OR rules to evaluate role fit."""
    if not client:
        return base_score, "Heuristic score applied (API key missing)."

    print(f"    -> [Claude AI] Evaluating: {title[:45]} @ {company[:25]}...")

    skills_str = ", ".join(USER_PROFILE.get("skills", []))
    prompt = f"""You are a strict technical recruiter evaluating an internship posting for a 3rd-year B.Sc. Computer Engineering student based in Istanbul, Turkey, holding an EU (Hungarian) passport (no EU work visa needed).

Candidate Profile (from CV):
- Education: 3rd-year B.Sc. Computer Engineering (100% English, GPA 3.23, expected grad June 2028).
- Research & Experience: Undergraduate AI Researcher (NLP/NLG, Graph-to-Text, LLMs, Knowledge Graphs with Neo4j/SPARQL/Wikidata), former ML Intern at Microsoft AI Innovators Hub, IT Intern at Anadolu Hayat Emeklilik.
- Projects: ESC-50 Audio Classification (PyTorch 2D CNN, Librosa, STFT/Mel-Spectrograms, Docker), Stock Price Prediction (PyTorch LSTM/GRU).
- Core Skills: {skills_str}
- Availability: ONLY Late May to Mid-September 2027 (maximum 3 to 4 months full-time). Cannot relocate in Winter/Spring or commit to a mandatory 6-month stay.
- Languages: English (fluent), Turkish (native). NO German, NO Dutch.

BOOLEAN EVALUATION RULES (Apply AND vs OR logic carefully):
1. DEGREE (OR vs ONLY):
   - PASS if B.Sc. / Bachelor's / Undergraduate students are eligible, INCLUDING "Bachelor's OR Master's" or "B.Sc., M.Sc., or PhD".
   - REJECT (score 0-20) ONLY if strictly limited to Master's or PhD students (no Bachelor's option) or requires a graduation thesis (Abschlussarbeit / Afstudeerstage).
2. LANGUAGE (OR vs AND):
   - PASS if English is sufficient, INCLUDING "English OR German" or "English (German/Dutch is a plus)".
   - REJECT (score 0-20) if German or Dutch is MANDATORY (e.g., "English AND German", "Very good German", "Deutsch C1/C2", "Dutch required") or if the posting is written entirely in German/Dutch implying a non-English workplace.
3. DURATION & START DATE:
   - PASS if Summer 2027 (Late May–Mid Sept), 2–4 months, or if start date/duration is flexible or unspecified.
   - REJECT (score 0-20) if fixed start date is Jan/Feb/Mar/Apr 2027, or if a mandatory 6-month full-time duration is strictly required.
4. ROLE TYPE:
   - REJECT (score 0-20) if it is a part-time "Werkstudent" / Working Student role requiring active enrollment at a local German/Dutch university.

Job Title: {title}
Company: {company}
Location: {location}
Description:
{description[:3500]}

Respond ONLY with valid JSON (no markdown, no extra text):
{{"score": <integer 0-100>, "reason": "<one concise sentence explaining the fit or exact disqualifier>"}}"""

    raw_text = ""
    try:
        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_text = next(
            (block.text for block in response.content if block.type == "text"), ""
        ).strip()

        json_match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if not json_match:
            raise ValueError(f"No JSON found in: {raw_text[:100]!r}")
        data = json.loads(json_match.group(0))

        ai_score = max(0, min(100, int(data.get("score", base_score))))
        reason = str(data.get("reason", "Evaluated by Claude Haiku.")).strip()
        status = "PASS" if ai_score >= 40 else "REJECT"
        print(f"       [{status} {ai_score}%] {title[:35]} -> {reason}")
        return ai_score, reason

    except Exception as e:
        print(f"       [!] API fallback ({type(e).__name__}): {e}")
        return base_score, f"Fallback heuristic score (API error: {type(e).__name__})"


def evaluate_job(job, use_ai=True):
    """
    Evaluates job suitability using Stage 1 safe regex + Stage 2 Claude Boolean logic.
    """
    title = job.get("title", "").strip()
    description = job.get("description", "").strip()
    full_text = f"{title} {description}".lower()
    title_lower = title.lower()

    # Stage 1a: Unambiguous structural disqualifiers
    for forbidden in HARD_REGEX_BLOCKLIST:
        if re.search(r"\b" + re.escape(forbidden) + r"\b", full_text):
            return None

    # Stage 1b: Custom blacklist from config.py
    blacklist = USER_PROFILE.get("blacklist_keywords", [])
    for forbidden in blacklist:
        pattern = r"\b" + re.escape(forbidden) + r"\b"
        if re.search(pattern, full_text):
            return None

    # Rule 2: Unpreferred Languages Check
    has_unpreferred = any(
        re.search(r"\b" + re.escape(lang) + r"\b", full_text)
        for lang in USER_PROFILE.get("unpreferred_languages", [])
    )
    has_python = bool(re.search(r"\bpython\b", full_text))
    if has_unpreferred and not has_python:
        return None

    # Skill Matching
    matched_skills = []
    missing_skills = []
    for skill in USER_PROFILE.get("skills", []):
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, full_text):
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    # Stage 1c: Heuristic Scoring
    score = 30
    if any(k in title_lower for k in ["machine learning", "ai", "audio", "speech", "nlp", "llm", "data", "python"]):
        score += 35
    if any(k in title_lower for k in ["intern", "internship", "praktikum", "trainee"]):
        score += 20

    score += len(matched_skills) * 4
    score = min(100, score)

    if score < 40:
        return None

    company = job.get("company", "Tech Enterprise")
    location = job.get("location", "Europe / Remote")
    ai_reason = "Heuristic match based on Python/ML profile."

    # Stage 2: Claude AI Boolean & Semantic Evaluation
    if use_ai:
        score, ai_reason = _score_with_claude(
            title=title,
            company=company,
            location=location,
            description=description,
            base_score=score,
        )
        if score < 40:
            return None

    return {
        "title": title,
        "company": company,
        "location": location,
        "url": job.get("url", "#"),
        "source": job.get("source", "Aggregator"),
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills[:4],
        "ai_reason": ai_reason,
    }
