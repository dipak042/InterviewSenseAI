"""InterviewSense AI - backend API (FastAPI + Gemini).

Run from inside the backend folder:
    uvicorn main:app --reload --port 8000
"""
import json
import os
import re
import time
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel

# Read the .env that already lives in the project root (InterviewSenseAI/.env)
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

app = FastAPI(title="InterviewSense AI API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8443",
        "http://127.0.0.1:8443",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

_client: Optional[genai.Client] = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY is missing in your .env file")
        _client = genai.Client(api_key=key)
    return _client


def generate(contents, config=None):
    """Call Gemini with a few retries (the API sometimes returns a temporary 503)."""
    last_error: Optional[Exception] = None
    for attempt in range(3):
        try:
            return get_client().models.generate_content(model=MODEL, contents=contents, config=config)
        except HTTPException:
            raise
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            text = str(exc)
            if "503" in text or "UNAVAILABLE" in text or "429" in text:
                time.sleep(1.5 * (attempt + 1))
                continue
            break
    raise HTTPException(status_code=502, detail=f"AI service error: {last_error}")


# ---------------------------------------------------------------- models
class QuestionsRequest(BaseModel):
    role: str
    count: int = 5


class QuestionsResponse(BaseModel):
    questions: List[str]


class FeedbackAI(BaseModel):
    """What we ask Gemini to return."""

    score: int
    headline: str
    summary: str
    transcript: str
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    eye_contact_comment: str


class FeedbackResponse(FeedbackAI):
    label: str
    mode: str
    eye_contact: Optional[float] = None


def label_for(score: int) -> str:
    if score >= 85:
        return "STRONG ANSWER"
    if score >= 70:
        return "SOLID ANSWER"
    if score >= 50:
        return "DEVELOPING ANSWER"
    return "NEEDS MORE WORK"


# ---------------------------------------------------------------- routes
@app.get("/api/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.post("/api/questions", response_model=QuestionsResponse)
def questions(req: QuestionsRequest):
    role = req.role.strip()
    if not role:
        raise HTTPException(status_code=400, detail="Role or exam is required")
    count = max(3, min(req.count, 10))

    prompt = (
        f"Generate {count} realistic, varied interview questions for a candidate preparing for: {role}. "
        "Mix behavioural questions with role-specific ones. Keep each question to one or two sentences. "
        f"Return only a JSON array of exactly {count} strings."
    )
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=list[str])
    response = generate(prompt, config)

    items: List[str] = []
    try:
        data = json.loads(response.text)
        if isinstance(data, list):
            items = [str(x).strip() for x in data if str(x).strip()]
    except Exception:  # noqa: BLE001
        pass
    if not items:  # fallback: parse a numbered list
        for line in (response.text or "").splitlines():
            line = re.sub(r"^\s*[\d]+[.)]\s*", "", line).strip()
            if len(line) > 10:
                items.append(line)
    if not items:
        raise HTTPException(status_code=502, detail="AI returned no questions, please try again")
    return QuestionsResponse(questions=items[:count])


@app.post("/api/feedback", response_model=FeedbackResponse)
def feedback(
    question: str = Form(...),
    role: str = Form(""),
    mode: str = Form("text"),
    answer_text: str = Form(""),
    eye_contact: Optional[float] = Form(None),
    audio: Optional[UploadFile] = File(None),
):
    if mode not in ("text", "audio", "video"):
        raise HTTPException(status_code=400, detail="mode must be text, audio or video")

    audio_bytes = b""
    if mode == "text":
        if len(answer_text.strip()) < 5:
            raise HTTPException(status_code=400, detail="Please write an answer first")
    else:
        if audio is None:
            raise HTTPException(status_code=400, detail="Please record an audio answer first")
        audio_bytes = audio.file.read()
        if len(audio_bytes) < 1000:
            raise HTTPException(status_code=400, detail="The recording is empty or too short")

    parts = [
        "You are an expert interview coach. Be honest, specific and encouraging.",
        f"Target role or exam: {role or 'general interview'}",
        f'Interview question: "{question}"',
    ]
    if mode == "text":
        parts.append(f'The candidate typed this answer:\n"""{answer_text}"""')
    else:
        parts.append(
            "The candidate's spoken answer is in the attached audio. First write a faithful transcript, "
            "then judge it. Also comment on clarity, pace and filler words (um, uh, like) you hear."
        )
    if mode == "video" and eye_contact is not None:
        parts.append(
            f"Webcam face tracking measured eye contact for {eye_contact:.0f}% of the answer "
            "(higher is better, above 70% is good)."
        )
    parts.append(
        "Return JSON with: score (integer 0-100), headline (one short sentence), summary (2-3 sentences), "
        "transcript (empty string for typed answers), strengths (2-3 short items), weaknesses (2-3 short items), "
        "suggestions (2-3 short, actionable items), eye_contact_comment (one sentence; empty string if no eye "
        "contact data was provided)."
    )
    prompt = "\n".join(parts)

    contents = [prompt]
    if audio_bytes:
        contents.append(types.Part.from_bytes(data=audio_bytes, mime_type=audio.content_type or "audio/wav"))

    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=FeedbackAI)
    response = generate(contents, config)

    try:
        data = FeedbackAI.model_validate(json.loads(response.text))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Could not read the AI feedback: {exc}")

    score = max(0, min(100, data.score))
    return FeedbackResponse(
        **{**data.model_dump(), "score": score},
        label=label_for(score),
        mode=mode,
        eye_contact=eye_contact,
    )
