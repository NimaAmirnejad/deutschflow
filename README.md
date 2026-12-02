# DeutschFlow 🇩🇪

**Real-world German, one conversation at a time.**

A free, theory-grounded Streamlit web app that trains A1–A2 learners in the German they
actually need: ordering, shopping, working, asking the way, going to the doctor, renting a
flat and dealing with a bank. Built as an educational-technology master's project and demo
piece — the pedagogy is visible in the interface, not only in the documentation.

---

## Why this exists

Most beginner German apps teach isolated vocabulary. DeutschFlow starts from a different
pitch: **"Can you survive this conversation?"** Each unit is a real situation with a short
dialogue, the survival phrases inside it, and a role-play where the learner must write and
speak their way through it.

The design is anchored in **three complementary theories**:

| Theory | What it contributes | Where you can see it |
|---|---|---|
| **Vygotsky — ZPD & scaffolding** | Guidance just beyond independent ability | Progressive hints (1 → 3) appear *before* the model answer; next scenario follows learner level |
| **Krashen — i+1 input & affective filter** | Comprehensible input, low anxiety | Graded A1/A2 dialogues, translations on demand, no timers, no red failure screens, unlimited retries |
| **Swain — Comprehensible Output** | Noticing the gap drives learning | Writing + speaking tasks and an explicit *"you meant / you said"* note |

Supporting layers: behaviourist immediate feedback and XP, Ebbinghaus-style spaced
repetition (SM-2), and Mayer's multimedia principles in the visual design.

Full rationale with citations: **[THEORY.md](THEORY.md)** · Technical design:
**[ARCHITECTURE.md](ARCHITECTURE.md)**.

---

## Features

- **7 real-world scenarios** — Café & Restaurant, Shopping & Returns, Workplace & Small
  Talk, Directions & Transport, Doctor & Pharmacy, Housing & Appointments, Bank & Paperwork.
- **Six-step practice loop per scenario** — Watch → Learn → Write → Speak → Reflect → Review.
- **All four skills** — graded reading dialogues, browser text-to-speech listening,
  guided writing, and speaking via the free Web Speech API (microphone audio never leaves
  the device).
- **Progressive scaffolding** — reveal one hint at a time; only then the model answer.
- **Spaced-repetition flashcards** — SM-2 scheduler with a daily due queue (1 day → 6 days
  → expanding intervals).
- **Grammar micro-drills** — one high-yield point per situation with instant explanation.
- **Progress dashboard** — XP, levels, day streaks, skill growth, scenario coverage and
  recent activity.
- **CEFR self-assessment** — 10 can-do statements seed the learner model and the i+1
  recommendation.
- **Certificate export** — dependency-free, printable PDF (plus an HTML fallback).
- **Optional AI feedback** — OpenAI, Gemini or Groq via a single adapter; **works 100% free
  with no key** using a deterministic rule-based tutor.

---

## Quickstart

Requires Python 3.9+ (tested on 3.13).

```bash
cd deutschflow
pip install -r requirements.txt
python -m streamlit run app.py
```

Open <http://localhost:8501>. On Windows you can also double-click `run_local.bat`.

The app creates `data/deutschflow.db` on first run. Everything is local — no account, no
database service, no tracking.

---

## Optional AI setup

The app detects a key automatically and falls back to the offline tutor on any error.
Create `.streamlit/secrets.toml` (gitignored):

```toml
AI_PROVIDER = "auto"          # auto | openai | gemini | groq | offline

OPENAI_API_KEY = "sk-..."
# GEMINI_API_KEY = "..."
# GROQ_API_KEY = "..."
```

Or use environment variables, e.g. `$env:OPENAI_API_KEY = "sk-..."` in PowerShell.
Optional model overrides: `OPENAI_MODEL`, `GEMINI_MODEL`, `GROQ_MODEL`, `AI_PROVIDER`.

The system prompt itself encodes the pedagogy: give one hint first, never be harsh, and
show the intended-vs-actual gap. The offline fallback implements the same rules locally.

---

## Deploy for free (Streamlit Community Cloud)

1. Push this folder to a public GitHub repository.
2. Go to <https://share.streamlit.io> → **New app**.
3. Repository = your repo, branch = `main`, main file = `app.py`.
4. (Optional) add the same keys under **Advanced settings → Secrets**.
5. Deploy. A shareable URL appears within a minute.

No paid tier, no credit card. SQLite resets on each cold start, which is fine for a demo —
the app handles a read-only filesystem gracefully.

---

## Project structure

```
deutschflow/
├── app.py                          # Home / landing page
├── pages/
│   ├── 1_Real-World_Practice.py    # The six-step scenario loop
│   ├── 2_Vocabulary_and_Grammar.py # SRS deck + grammar drills
│   ├── 3_Progress.py               # Analytics + certificate
│   ├── 4_CEFR_Assessment.py        # Can-do self-check
│   └── 5_Theory_and_Research.py    # In-app theory mapping + references
├── src/
│   ├── content/scenarios.py        # All 7 scenarios + CEFR descriptors
│   ├── core/
│   │   ├── storage.py              # SQLite schema and queries
│   │   ├── srs.py                  # SM-2 scheduling
│   │   └── theory.py               # Scaffolding, i+1, gap feedback, XP levels
│   ├── ai/
│   │   ├── provider.py             # OpenAI / Gemini / Groq adapter + fallback
│   │   └── offline.py              # Deterministic feedback engine
│   └── ui/
│       ├── components.py           # Nav, TTS, speech recognition, notes
│       └── certificate.py          # Minimal dependency-free PDF writer
├── .streamlit/config.toml          # Free-tier-friendly theme/settings
├── requirements.txt                # One dependency: streamlit
├── THEORY.md
├── ARCHITECTURE.md
└── LICENSE
```

---

## Using this in a CV or interview

Concrete demonstration script (2 minutes):

1. Open **CEFR Check** and complete the self-assessment → level is stored.
2. Open **Real-World Practice → Café** and play a dialogue line (listening).
3. Reveal hint 1, then intentionally write a slightly wrong sentence → show the
   *you meant / you said* gap note (Swain) and the encouraging hint-first feedback
   (Krashen + Vygotsky).
4. Repeat the same line in the **Speak** tab with the microphone (output).
5. Open **Vocabulary & Grammar**, rate a flashcard, then **Progress** and download the
   certificate.

Talking point: *"I designed the feedback loop from the theories outward — every
interaction element maps to a named construct, and the implementation stays free and
self-hostable by design."*

---

## Limitations & roadmap

- SQLite on Streamlit Cloud is ephemeral; a persistent database would be needed for real cohorts.
- Speech recognition depends on browser support (Chrome/Edge) and microphone permission.
- AI feedback is short-form; it is not a replacement for a teacher's detailed correction.
- Content covers A1–A2 only; B1+ scenarios and spaced grammar review are future work.
- No multi-user accounts or teacher dashboard yet (planned as the next iteration).

---

## License

MIT — see [LICENSE](LICENSE). Built for educational use and portfolio demonstration.
