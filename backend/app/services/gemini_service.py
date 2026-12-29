import json
import re
import httpx
from app.core.config import get_settings


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL)
    return json.loads(cleaned)


async def _call_gemini(prompt: str) -> dict | None:
    settings = get_settings()
    api_key = settings.GEMINI_API_KEY.strip()
    if not api_key or api_key.startswith("your_"):
        return None

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.GEMINI_MODEL}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
        },
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code != 200:
                return None
            data = resp.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            return _extract_json(raw_text)
    except Exception:
        return None


async def analyze_ats(resume_text: str, job_description: str, job_title: str = "Target Role") -> dict:
    prompt = f"""You are an expert technical recruiter and ATS engine.
Analyze the following resume against the job description for '{job_title}'.
Return strictly valid JSON with keys:
- "ats_score": integer 0-100
- "matched_keywords": list of up to 10 matched technical/role keywords
- "missing_keywords": list of up to 8 important missing keywords from the JD
- "suggestions": list of 4 concise, actionable bullet improvements
- "summary": 2-sentence executive assessment

JOB DESCRIPTION:
{job_description[:4000]}

RESUME:
{resume_text[:6000]}
"""
    ai_result = await _call_gemini(prompt)
    if ai_result and isinstance(ai_result.get("ats_score"), (int, float)):
        return {
            "ats_score": max(0, min(100, int(ai_result["ats_score"]))),
            "matched_keywords": list(ai_result.get("matched_keywords", []))[:10],
            "missing_keywords": list(ai_result.get("missing_keywords", []))[:8],
            "suggestions": list(ai_result.get("suggestions", []))[:5],
            "summary": str(ai_result.get("summary", "")),
            "provider": "gemini",
        }

    # Deterministic Demo/Fallback mode (never crashes when GEMINI_API_KEY is absent)
    stop_words = {"with", "that", "this", "from", "have", "will", "your", "team", "work", "experience", "using", "skills"}
    jd_tokens = {w for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", job_description.lower()) if w not in stop_words}
    res_tokens = {w for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", resume_text.lower()) if w not in stop_words}

    matched = sorted(jd_tokens & res_tokens)[:10]
    missing = sorted(jd_tokens - res_tokens)[:8]
    ratio = (len(matched) / max(1, min(len(jd_tokens), 18))) * 100
    score = max(28, min(95, int(round(ratio * 0.85 + 15))))

    return {
        "ats_score": score,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "suggestions": [
            f"Incorporate high-priority JD terms like {', '.join(missing[:3]) or 'core role metrics'} into your project bullets.",
            "Quantify impact with numbers (e.g., latency reduced by 35%, 99.9% uptime, or users served).",
            "Place your strongest matching technical skills in a dedicated Skills section near the top.",
            "Connect your GEMINI_API_KEY on the backend to unlock deep semantic Gemini 2.5 Flash resume rewriting.",
        ],
        "summary": f"Demo ATS analysis for {job_title}: {len(matched)} overlapping keywords detected with a {score}% baseline match.",
        "provider": "demo",
    }


async def analyze_sentiment(text: str) -> dict:
    prompt = f"""You are an interview communication coach fluent in both English and Hinglish (Hindi-English code-mixed text).
Analyze the following student interview response or placement feedback.
Return strictly valid JSON with keys:
- "sentiment": one of "Positive", "Neutral", "Negative"
- "confidence": integer 0-100
- "language": one of "English", "Hinglish", "Hindi"
- "tone_coaching": 2-3 sentences of constructive interview communication coaching
- "key_phrases": list of up to 5 notable phrases from the text

TEXT:
{text[:3000]}
"""
    ai_result = await _call_gemini(prompt)
    if ai_result and ai_result.get("sentiment") in ("Positive", "Neutral", "Negative"):
        return {
            "sentiment": ai_result["sentiment"],
            "confidence": max(0, min(100, int(ai_result.get("confidence", 80)))),
            "language": str(ai_result.get("language", "English")),
            "tone_coaching": str(ai_result.get("tone_coaching", "")),
            "key_phrases": list(ai_result.get("key_phrases", []))[:5],
            "provider": "gemini",
        }

    # Demo/Fallback English + Hinglish sentiment heuristic
    lower = text.lower()
    hinglish_markers = {"hai", "nahi", "acha", "achha", "bahut", "thoda", "yaar", "kar", "kya", "mera", "bhai", "badiya", "mushkil"}
    pos_words = {"confident", "excited", "great", "good", "achieved", "built", "solved", "achha", "acha", "badiya", "ready", "happy", "love"}
    neg_words = {"nervous", "worried", "failed", "bad", "mushkil", "dar", "confused", "stressed", "reject", "weak", "problem", "nahi"}

    words = set(re.findall(r"[a-zA-Z]+", lower))
    is_hinglish = bool(words & hinglish_markers)
    pos_hits = len(words & pos_words)
    neg_hits = len(words & neg_words)

    if pos_hits > neg_hits:
        sentiment, conf = "Positive", 82
        coaching = "Your tone sounds proactive and confident. Keep anchoring your answers with concrete STAR (Situation, Task, Action, Result) examples."
    elif neg_hits > pos_hits:
        sentiment, conf = "Negative", 78
        coaching = "Your response signals hesitation or self-doubt. Reframe challenges as learning outcomes and highlight what you built or improved."
    else:
        sentiment, conf = "Neutral", 72
        coaching = "Your tone is balanced and factual. Add a touch more enthusiasm and measurable impact to stand out to campus recruiters."

    return {
        "sentiment": sentiment,
        "confidence": conf,
        "language": "Hinglish" if is_hinglish else "English",
        "tone_coaching": f"{coaching} (Demo Mode — set GEMINI_API_KEY for full Gemini 2.5 Flash coaching.)",
        "key_phrases": [w for w in list(words & (pos_words | neg_words | hinglish_markers))[:5]],
        "provider": "demo",
    }
