"""RACE voice console: a password-protected web front end for OpenJarvis.

The browser listens for "Hey Reese" / "Hey RACE" / "Hey Jarvis", sends the
request here, and this gateway:

  1. routes it to one of nine agents (Reese, Sam, Mahesh, ...),
  2. sends it to the OpenJarvis server's /v1/chat/completions with that
     agent's persona (SOUL.md) as the system prompt,
  3. returns the answer, which the browser shows and speaks.

Environment:
  RACE_PASSWORD      team password for the console (required)
  SESSION_SECRET     random string used to sign the login cookie (required)
  OPENJARVIS_URL     OpenJarvis server, default http://127.0.0.1:8001
  OPENJARVIS_API_KEY key the OpenJarvis server expects, if any
  MODEL              model name, default claude-sonnet-5-5
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import time
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
SKILL_DIR = Path(os.environ.get("RACE_SKILL_DIR", HERE.parent / "skills" / "race-dnt"))
WEB_DIR = HERE / "web"

PASSWORD = os.environ.get("RACE_PASSWORD", "")
SECRET = os.environ.get("SESSION_SECRET", "")
OJ_URL = os.environ.get("OPENJARVIS_URL", "http://127.0.0.1:8001").rstrip("/")
OJ_KEY = os.environ.get("OPENJARVIS_API_KEY", "")
MODEL = os.environ.get("MODEL", "claude-sonnet-5-5")
COOKIE = "race_session"
SESSION_SECONDS = 12 * 3600

# ---------------------------------------------------------------- agents ---
ORDER = ["reese", "sam", "mahesh", "priya", "arjun", "kabir", "nisha", "rohan", "meera"]
AGENTS = {
    "reese": dict(name="Reese", role="Host", scene="start", voice=0),
    "sam": dict(name="Sam", role="The RACE story", scene="journey", voice=1),
    "mahesh": dict(name="Mahesh", role="Why RACE", scene="tomorrow", voice=2),
    "priya": dict(name="Priya", role="The platform", scene="platform", voice=3),
    "arjun": dict(name="Arjun", role="Adoption and AI Miles", scene="miles", voice=1),
    "kabir": dict(name="Kabir", role="Monetisation and Microsoft", scene="vendors", voice=2),
    "nisha": dict(name="Nisha", role="The DNT story and market", scene="evolution", voice=3),
    "rohan": dict(name="Rohan", role="The DNT engine", scene="onboarding", voice=1),
    "meera": dict(name="Meera", role="DNT growth", scene="tracker", voice=3),
}
ALIASES = {"reese": ["host"], "meera": ["mira"]}

TOPICS = [
    ("meera", ["categor", "must-have", "must have", "gocomet", "listing fee", "revenue model",
               "two-way", "local to global", "global to local", "200", "grant", "tracker",
               "partner map", "telegram", "pipeline"]),
    ("rohan", ["accelerat", "venture", " vc", "startup", "onboarding", "self-launch",
               "self launch", "self-scale", "self scale", "channel service", "recruit"]),
    ("nisha", ["dnt", "digital native", "isv", "canalys", "peer"]),
    ("kabir", ["vendor", "oracle", "aws", "cisco", "microsoft", "price", "pricing",
               "training room", "business case", "monetis", "monetiz", "core of excellence", "naming"]),
    ("arjun", ["adoption", "roadmap", "miles", "aisles", "tier", "leaderboard",
               "fly better", "proposition", "fatigue", "come back", "return"]),
    ("priya", ["demo", "video", "walkthrough", "walk-through", "feature", "platform",
               "blueprint code", "access code", "physical", "nda", "data", "confidential"]),
    ("mahesh", ["why", "customer", "gartner", "compet", "distributor", "maturity",
                "advantage", "coe", "centre", "center", " ip", "intellectual"]),
    ("sam", ["race", "story", "origin", "began", "history", "journey", "orchestrat", "built"]),
]
WAKE = re.compile(
    r"^\W*(?:hey|hi|hello|ok|okay|a)[\s,]+"
    r"(?:reese|reece|rees|race|rays|jarvis|jarvas|travis)\b[\s,.!?:]*",
    re.IGNORECASE,
)
NEXT = re.compile(r"^\W*(next|carry on|continue|go on)\b", re.I)
BACK = re.compile(r"^\W*(back|previous|go back)\b", re.I)
START = re.compile(r"\b(start the show|start the presentation|from the top|begin the show)\b", re.I)
CLOSE = re.compile(r"\b(wrap up|wrap it up|decisions|close|closing)\b", re.I)


def strip_wake(text: str) -> str:
    m = WAKE.match(text.strip())
    return text.strip()[m.end():].strip() if m else text.strip()


def route(request: str, last: Optional[str]) -> tuple[str, str]:
    low = f" {request.lower()} "
    if not request:
        return "reese", "The user only said the wake phrase. Greet them in one sentence and ask: RACE or DNT?"
    if START.search(low):
        return "reese", "Give the opening and hand over to Sam."
    if CLOSE.search(low):
        return "reese", "Give the six closing decisions."
    if last in AGENTS and NEXT.match(request):
        nxt = ORDER[(ORDER.index(last) + 1) % len(ORDER)]
        return nxt, f"Present your part from the start. The previous speaker was {AGENTS[last]['name']}."
    if last in AGENTS and BACK.match(request):
        return ORDER[(ORDER.index(last) - 1) % len(ORDER)], "Present your part again, briefly."
    for agent in ORDER:
        for word in [agent] + ALIASES.get(agent, []):
            if re.search(rf"\b{word}\b", low):
                return agent, request
    for agent, words in TOPICS:
        if any(w in low for w in words):
            return agent, request
    return "reese", request


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _skill_rules() -> str:
    text = _read(SKILL_DIR / "SKILL.md")
    m = re.search(r"## Rules for every agent.*", text, re.S)
    return m.group(0) if m else ""


def system_prompt(agent: str) -> str:
    soul = _read(SKILL_DIR / "assets" / "personas" / agent / "SOUL.md")
    track = _read(SKILL_DIR / "references" / f"{agent}.md")
    return (
        f"{soul}\n\n{_skill_rules()}\n\n# Full talk track\n{track}\n\n"
        "Your reply will be spoken aloud. Use plain sentences: no markdown, "
        "no bullet symbols, no tables, no emoji."
    )


# ------------------------------------------------------------------ auth ---
def _sign(expiry: int) -> str:
    mac = hmac.new(SECRET.encode(), str(expiry).encode(), hashlib.sha256).hexdigest()
    return f"{expiry}.{mac}"


def _valid(token: Optional[str]) -> bool:
    if not token or not SECRET or "." not in token:
        return False
    expiry, _, mac = token.partition(".")
    if not expiry.isdigit() or int(expiry) < time.time():
        return False
    return hmac.compare_digest(_sign(int(expiry)), token)


app = FastAPI(title="RACE voice console", docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    if not _valid(request.cookies.get(COOKIE)):
        return FileResponse(WEB_DIR / "login.html")
    return FileResponse(WEB_DIR / "index.html")


@app.post("/login")
def login(password: str = Form(...)):
    if not PASSWORD or not SECRET:
        raise HTTPException(503, "The console is not configured: set RACE_PASSWORD and SESSION_SECRET.")
    if not hmac.compare_digest(password.encode(), PASSWORD.encode()):
        return RedirectResponse("/?error=1", status_code=303)
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie(COOKIE, _sign(int(time.time()) + SESSION_SECONDS), max_age=SESSION_SECONDS,
                    httponly=True, secure=os.environ.get("INSECURE_COOKIE") != "1", samesite="lax")
    return resp


@app.post("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie(COOKIE)
    return resp


class Ask(BaseModel):
    text: str = Field(max_length=1000)
    last: Optional[str] = None


@app.get("/api/agents")
def agents(request: Request):
    if not _valid(request.cookies.get(COOKIE)):
        raise HTTPException(401, "Sign in first.")
    return [{"id": a, **AGENTS[a]} for a in ORDER]


@app.post("/api/ask")
async def ask(body: Ask, request: Request):
    if not _valid(request.cookies.get(COOKIE)):
        raise HTTPException(401, "Sign in first.")
    agent, instruction = route(strip_wake(body.text), body.last)
    headers = {"Authorization": f"Bearer {OJ_KEY}"} if OJ_KEY else {}
    payload = {
        "model": MODEL,
        "stream": False,
        "max_tokens": 600,
        "messages": [
            {"role": "system", "content": system_prompt(agent)},
            {"role": "user", "content": instruction},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(f"{OJ_URL}/v1/chat/completions", json=payload, headers=headers)
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:  # report, never hide
        return JSONResponse(
            {"agent": agent, "error": f"OpenJarvis did not answer: {type(exc).__name__}"},
            status_code=502,
        )
    name = AGENTS[agent]["name"]
    if not text.lower().startswith(name.lower()):
        text = f"{name}: {text}"
    return {"agent": agent, **AGENTS[agent], "text": text}
