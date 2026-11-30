#!/usr/bin/env python3
"""Hands-free "Hey Reese" / "Hey RACE" / "Hey Jarvis" listener for the race-dnt skill.

OpenJarvis transcribes speech and speaks replies, but `jarvis chat --voice`
waits for Enter before each turn. This script adds an always-on wake phrase:

    1. Listen to the microphone for a short burst of speech.
    2. Transcribe it with the OpenJarvis speech backend (faster-whisper),
       with "Reese, RACE, Jarvis" and the agent names as a vocabulary hint.
    3. If it starts with a wake phrase, route the rest to one agent persona
       (Sam, Mahesh, ...) and run `jarvis ask --persona <agent>`.
    4. Speak the reply with the OpenJarvis TTS backend, then listen again.

Run it from the OpenJarvis environment:

    uv run python ~/.openjarvis/skills/github/race-dnt/scripts/wake_listener.py
    uv run python .../wake_listener.py --text      # type instead of speaking
    uv run python .../wake_listener.py --self-test # check routing, no mic

Say "Hey Reese, goodbye" (or press Ctrl-C) to stop.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from typing import Optional, Tuple

WAKE = re.compile(
    r"^\W*(?:hey|hi|hello|ok|okay|a)[\s,]+"
    r"(?P<wake>reese|reece|rees|reese's|race|rays|jarvis|jarvas|travis)\b[\s,.!?:]*",
    re.IGNORECASE,
)

ORDER = ["reese", "sam", "mahesh", "priya", "arjun", "kabir", "nisha", "rohan", "meera"]
NAMES = {a: a.capitalize() for a in ORDER}
ALIASES = {"reese": ["reese", "host"], "sam": ["sam"], "mahesh": ["mahesh"],
           "priya": ["priya"], "arjun": ["arjun"], "kabir": ["kabir"],
           "nisha": ["nisha"], "rohan": ["rohan"], "meera": ["meera", "mira"]}

# Topic keywords, checked in this order so specific topics win over general ones.
TOPICS = [
    ("meera", ["categor", "must-have", "must have", "gocomet", "listing fee", "revenue model",
               "two-way", "local to global", "global to local", "200", "grant", "tracker",
               "partner map", "telegram", "pipeline"]),
    ("rohan", ["accelerat", "venture", " vc", "startup", "onboarding", "self-launch",
               "self launch", "self-scale", "self scale", "channel service", "recruit"]),
    ("nisha", ["dnt", "digital native", "isv", "canalys", "marketplace market", "peer"]),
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

EXIT = re.compile(r"\b(goodbye|good bye|stop listening|that's all|that is all)\b", re.I)
NEXT = re.compile(r"^\W*(next|carry on|continue|go on)\b", re.I)
BACK = re.compile(r"^\W*(back|previous|go back)\b", re.I)
START = re.compile(r"\b(start the show|start the presentation|from the top|begin the show)\b", re.I)
CLOSE = re.compile(r"\b(wrap up|wrap it up|decisions|close|closing)\b", re.I)

HOTWORDS = "Hey Reese, RACE, Jarvis, " + ", ".join(NAMES[a] for a in ORDER[1:]) + ", DNT, CloudQuarks"


def strip_wake(text: str) -> Optional[str]:
    """Return the request after the wake phrase, '' for a bare wake phrase, or None."""
    m = WAKE.match(text.strip())
    if not m:
        return None
    return text.strip()[m.end():].strip()


def route(request: str, last: Optional[str]) -> Tuple[str, str]:
    """Pick the agent and the instruction for one request."""
    low = f" {request.lower()} "
    if not request:
        return "reese", "The user only said the wake phrase. Greet them in one sentence and ask: RACE or DNT?"
    if START.search(low):
        return "reese", "Give the opening and hand over to Sam."
    if CLOSE.search(low):
        return "reese", "Give the six closing decisions."
    if NEXT.match(request) and last:
        i = ORDER.index(last)
        nxt = ORDER[(i + 1) % len(ORDER)]
        return nxt, f"Present your part from the start. The previous speaker was {NAMES[last]}."
    if BACK.match(request) and last:
        i = ORDER.index(last)
        prv = ORDER[(i - 1) % len(ORDER)]
        return prv, "Present your part again, briefly."
    for agent, words in ALIASES.items():
        if any(re.search(rf"\b{w}\b", low) for w in words):
            return agent, request
    for agent, words in TOPICS:
        if any(w in low for w in words):
            return agent, request
    return "reese", request


def ask_agent(agent: str, instruction: str) -> str:
    jarvis = shutil.which("jarvis")
    if not jarvis:
        return f"{NAMES[agent]}: I can't reach OpenJarvis. Install it and make sure `jarvis` is on PATH."
    prompt = (
        f"Use the race-dnt skill. You are {NAMES[agent]}; answer only as {NAMES[agent]}, "
        f"starting with '{NAMES[agent]}:'. Request: {instruction}"
    )
    proc = subprocess.run(
        [jarvis, "ask", "--persona", agent, "--json", prompt],
        capture_output=True, text=True, timeout=300,
    )
    out = proc.stdout.strip()
    try:
        return json.loads(out).get("content", "").strip() or out
    except json.JSONDecodeError:
        return out or proc.stderr.strip() or f"{NAMES[agent]}: no answer."


def self_test() -> int:
    cases = [
        ("Hey Reese", "reese"), ("hey race, tell me the RACE story", "sam"),
        ("Hey Jarvis, Mahesh, why does this matter?", "mahesh"),
        ("Hey Reese, play the walkthrough video", "priya"),
        ("Hey Reese, how do AI Miles work?", "arjun"),
        ("Hey Jarvis, what about the Microsoft opportunity?", "kabir"),
        ("Hey Reese, what is a DNT?", "nisha"), ("Hey Reese, how does onboarding work?", "rohan"),
        ("Hey Reese, show the ISV tracker on Telegram", "meera"),
        ("Hey Reese, wrap up", "reese"), ("Hey Reese, start the show", "reese"),
        ("Hey Reese, next", "mahesh"),
    ]
    ok = True
    for text, want in cases:
        req = strip_wake(text)
        got, _ = route(req or "", last="sam")
        flag = "ok " if got == want else "BAD"
        ok &= got == want
        print(f"{flag} {text!r:58} -> {got}")
    print("not a wake phrase ->", strip_wake("tell me about RACE"))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text", action="store_true", help="type utterances instead of using the microphone")
    ap.add_argument("--no-speak", action="store_true", help="print replies without text-to-speech")
    ap.add_argument("--self-test", action="store_true", help="check wake phrase and routing, then exit")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    session = console = None
    if not args.text or not args.no_speak:
        try:
            from rich.console import Console
            from openjarvis.cli._voice_chat import VoiceSession, speak
            from openjarvis.core.config import load_config
            console = Console()
            session = VoiceSession(load_config())
            session.warm_up()
        except Exception as exc:  # pragma: no cover - environment dependent
            print(f"OpenJarvis speech is not available ({exc}). Install: uv sync --extra speech --extra voice")
            if not args.text:
                return 1
            args.no_speak = True

    def hear() -> str:
        if args.text:
            return input("You> ")
        from openjarvis.speech.voice_io import record_until_silence
        audio = record_until_silence(max_seconds=12)
        backend = session.get_stt_backend()
        kwargs = {"format": "wav", "language": session.get_stt_language()}
        if getattr(backend, "supports_hotwords", False):
            kwargs["hotwords"] = HOTWORDS
        return backend.transcribe(audio, **kwargs).text or ""

    def say(text: str) -> None:
        print(text)
        if not args.no_speak:
            from openjarvis.cli._voice_chat import speak
            speak(text, console, session)

    print('Listening for "Hey Reese", "Hey RACE" or "Hey Jarvis". Ctrl-C to stop.')
    last: Optional[str] = None
    while True:
        try:
            heard = hear()
        except (KeyboardInterrupt, EOFError):
            break
        request = strip_wake(heard)
        if request is None:
            continue  # not addressed to us
        if EXIT.search(request):
            say("Reese: Thank you. Goodbye.")
            break
        if request == "" and not args.text:
            say("Reese here. RACE or DNT?")
            try:
                request = hear().strip()
            except (KeyboardInterrupt, EOFError):
                break
        agent, instruction = route(request, last)
        say(ask_agent(agent, instruction))
        last = agent
    return 0


if __name__ == "__main__":
    sys.exit(main())
