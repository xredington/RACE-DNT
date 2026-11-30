# RACE and DNT for OpenJarvis

A voice-led presentation skill for [OpenJarvis](https://github.com/open-jarvis/openjarvis).
A host called **Reese** and eight specialist agents each explain one part of the
RACE and DNT story. Scene numbers match the "RACE and DNT Journey" 3D page.

## Activation

Say any of these at the start of a sentence:

| Wake phrase | Notes |
|---|---|
| **Hey Reese** | Main phrase. "Reese" is how RACE is pronounced. |
| **Hey RACE** | Same thing, spelled the brand way. |
| **Hey Jarvis** | The standard OpenJarvis name also works. |

Variants the transcriber may produce ("Hey Reece", "Hey Rees", "Hi Reese", "OK Jarvis") are accepted.

Examples:

- "Hey Reese, start the show" — Reese opens, then hands to Sam
- "Hey Reese, bring in Mahesh" — Mahesh explains why RACE matters
- "Hey Jarvis, how do AI Miles work?" — routed to Arjun by topic
- "Hey Reese, next" / "Hey Reese, back" — move along the roster
- "Hey Reese, wrap up" — Reese gives the six decisions
- "Hey Reese, goodbye" — stop listening

## Who explains what

| Agent | Part | Scenes |
|---|---|---|
| **Reese** (host) | Opening, handoffs, the six closing decisions | Start, 26 |
| **Sam** | The RACE story: where it began, what was built, what it can become; orchestration | 01–02 |
| **Mahesh** | Why RACE: tomorrow's customers, competitive advantage, Physical COEs, RACE as IP | 03–04 |
| **Priya** | The platform: walkthrough video, features, web to COE, partner data confidence | 05, 11, 12 |
| **Arjun** | Adoption: the two bottlenecks, why partners return, AI Miles, tiers, proposition | 06–10 |
| **Kabir** | Monetisation: vendor environments and programmes, business case, Microsoft, naming | 13–15 |
| **Nisha** | The DNT story and why: ISV to DNT, market and competition | 16–17 |
| **Rohan** | The DNT engine: accelerator, Self-Launch onboarding, Self-Scale channel services | 18–20 |
| **Meera** | DNT growth: categories, revenue model, two-way expansion, 200 DNTs, partner map and the ISV Tracker | 21–25 |

Full talk tracks: `skills/race-dnt/references/<agent>.md`.
Personas (voice and rules): `skills/race-dnt/assets/personas/<agent>/SOUL.md`.

## Install

On the machine running OpenJarvis (this repository is private, so that machine's
git needs access to it, for example through `gh auth login`):

```bash
jarvis skill install github:race-dnt --url https://github.com/xredington/RACE-DNT --with-scripts
```

```bash
bash ~/.openjarvis/skills/github/race-dnt/scripts/install_personas.sh
```

Check it:

```bash
jarvis skill info race-dnt
```

```bash
jarvis ask --persona sam "Hey Reese, tell the RACE story"
```

## Hands-free wake word

OpenJarvis's own `jarvis chat --voice` waits for Enter before each turn, so the
skill includes a listener that waits for "Hey Reese" / "Hey RACE" / "Hey Jarvis"
and routes the request to the right agent.

With the standard one-line install, OpenJarvis lives in `~/.openjarvis/src` and its
Python environment in `~/.openjarvis/.venv`. Add the speech and voice extras:

```bash
cd ~/.openjarvis/src && uv pip install --python ~/.openjarvis/.venv/bin/python -e ".[speech,voice]"
```

The local voice also needs espeak-ng (`brew install espeak-ng` on macOS, `sudo apt install espeak-ng` on Ubuntu).

Start the listener:

```bash
~/.openjarvis/.venv/bin/python ~/.openjarvis/skills/github/race-dnt/scripts/wake_listener.py
```

Without a microphone, type instead:

```bash
~/.openjarvis/.venv/bin/python ~/.openjarvis/skills/github/race-dnt/scripts/wake_listener.py --text --no-speak
```

## Deploy on a server (anyone with the link and password can use it)

`jarvis/server/` runs OpenJarvis and a web voice console in one container:

- People open the site, enter the team password, press **Start listening**, and say "Hey Reese…".
- The browser turns speech into text, the server routes it to the right agent, OpenJarvis answers with that agent's persona using Claude, and the browser reads the answer aloud.
- Voice works in Chrome and Edge. Every browser can type.
- OpenJarvis itself is never exposed; only the password-protected console is public.

You need: a Render account (render.com) connected to your GitHub, and an Anthropic API key (console.anthropic.com).

1. In Render, choose **New > Blueprint** and pick the `xredington/RACE-DNT` repository. Render reads `render.yaml`.
2. Fill in the two secrets it asks for: `ANTHROPIC_API_KEY` and `RACE_PASSWORD` (the team password you will share). `SESSION_SECRET` is generated for you.
3. Press **Apply**. The first build takes several minutes.
4. Open the `https://race-voice-console.onrender.com` address Render shows, sign in with the team password, and test.
5. Share the address and the password with your colleagues.

The blueprint uses Render's paid Starter plan, because the free plan sleeps when idle and takes about a minute to wake. Anthropic bills each answer to your API key.

Any other host that runs Docker works too, from the `jarvis/` folder:

```bash
docker build -t race-voice .
```

```bash
docker run -p 10000:10000 -e ANTHROPIC_API_KEY=your-key -e RACE_PASSWORD=team-password -e SESSION_SECRET=long-random-text race-voice
```

Serve it over HTTPS: browsers only allow the microphone on secure sites, and the sign-in cookie is marked secure.

## Notes

- AI Miles values, tiers, vendor prices, the leaderboard and grants are proposed or illustrative. The agents are told to say so.
- The ISV pipeline lives in the ISV Tracker (tracker.redingtonx.ai), kept current through the team's Telegram bot.
