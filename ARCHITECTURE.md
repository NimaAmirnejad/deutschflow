# Architecture — DeutschFlow

## 1. Overview

DeutschFlow is a single-page Streamlit application with five additional pages. It is
designed for a **free-tier deployment**, which constrains the architecture:

- One Python dependency (`streamlit`).
- No external database, queue, cache or object storage.
- Optional third-party AI, with a guaranteed offline path.
- Browser APIs (Web Speech: TTS and recognition) instead of paid speech services.
- A hand-written PDF writer instead of a PDF library.

```
Browser (Streamlit UI)
   ├── Web Speech API  → TTS + speech-to-text
   └── components.html → transcript posted back into a Streamlit input
                │
        app.py / pages/*
                │
   ┌────────────┼──────────────────────────────┐
   │            │                              │
content     core/                         ai/
scenarios   storage · srs · theory        provider → [OpenAI|Gemini|Groq]
   │            │                              │
   │            └── SQLite data/deutschflow.db └── offline.py (fallback)
   └────────────────── ui/ (components, certificate)
```

---

## 2. Technology choices

| Choice | Reason |
|---|---|
| **Streamlit** | Fastest path from Python to a shareable web app; no front-end build step |
| **SQLite** | Zero setup, file-based, works locally and on Streamlit Cloud (ephemeral is acceptable for a demo) |
| **stdlib `urllib`** | REST calls to AI providers without adding `requests` |
| **Web Speech API** | Free listening and speaking practice with no API key |
| **Custom PDF writer** | Certificate export with no extra dependency |
| **Single source of content** | `scenarios.py` feeds UI, drills, flashcards and recommendations |

---

## 3. Modules

| Module | Responsibility |
|---|---|
| `app.py` | Landing page, pitch, navigation to the five tools |
| `pages/1_Real-World_Practice.py` | Six-step loop: Watch → Learn → Write → Speak → Reflect |
| `pages/2_Vocabulary_and_Grammar.py` | SM-2 review queue, manual card entry, grammar drills |
| `pages/3_Progress.py` | XP/level/streak analytics, coverage table, certificate export |
| `pages/4_CEFR_Assessment.py` | Can-do self-check, learner model seeding |
| `pages/5_Theory_and_Research.py` | In-app theory mapping and references |
| `src/content/scenarios.py` | 7 scenarios, CEFR descriptors, task/hint/drill definitions |
| `src/core/storage.py` | SQLite schema, profile, XP/events, progress, cards |
| `src/core/srs.py` | SM-2 scheduling and interval labels |
| `src/core/theory.py` | Pedagogical helpers shared by UI and AI layers |
| `src/ai/provider.py` | Provider detection, REST calls, JSON parsing, fallback orchestration |
| `src/ai/offline.py` | Deterministic similarity scoring and hint-first feedback |
| `src/ui/components.py` | Navigation, TTS, speech recorder, notes, badges |
| `src/ui/certificate.py` | Minimal PDF/HTML certificate generation |

---

## 4. Data flow — one practice attempt

1. Learner writes or speaks an answer in `pages/1`.
2. `ai.provider.evaluate(task, answer, scenario_title, use_ai)` is called.
3. `offline.evaluate()` always computes a baseline: normalised string similarity +
   keyword coverage, hint-first feedback, gap note, next step.
4. If a key is configured and `AI_PROVIDER != "offline"`, the same request is sent to the
   selected provider with a system prompt encoding the same pedagogy. The response is
   parsed; any failure silently returns the offline result.
5. The page displays score, feedback, gap and natural reformulation.
6. `storage.update_progress()` stores best score and attempt count;
   `storage.award_once()` grants XP exactly once per task;
   `storage.get_progress()` feeds the dashboard.

The key property is **graceful degradation**: the app never depends on network access to
be useful.

---

## 5. AI adapter design

```
active_provider()
  ├─ AI_PROVIDER == "offline"        → offline
  ├─ AI_PROVIDER in {openai,gemini,groq}
  │     └─ key present? → that provider : offline
  └─ "auto" → first provider with a key, else offline
```

- Secrets are read from `st.secrets` first, then environment variables.
- Models are overridable (`OPENAI_MODEL`, `GEMINI_MODEL`, `GROQ_MODEL`).
- A 20-second timeout prevents a dead API from hanging the UI.
- Responses must be JSON; malformed responses fall back to offline.
- The offline score is a transparent blend: `0.55 × string similarity + 0.45 × keyword
  coverage`. It rewards communicative success rather than perfect grammar, consistent
  with Krashen's and Swain's principles.

---

## 6. Data model

```sql
profile(key TEXT PRIMARY KEY, value TEXT)
  -- name, cefr_level, cefr_score

cards(id, scenario_id, front, back, example, ease, interval, repetitions, due, created)
  -- UNIQUE(scenario_id, front); SM-2 state lives here

progress(scenario_id, skill, attempts, best_score, completed, last_practiced)
  -- PRIMARY KEY(scenario_id, skill); skills: writing, speaking, reading, listening

events(id, day, kind, detail, xp, at)
  -- UNIQUE(kind, detail) enforces one-off rewards
  -- kinds: watch, task, speak, drill, review, assessment
```

All writes go through `storage.connect()`, which creates the `data/` directory on demand
and returns `None` when the filesystem is read-only. In that case the app still renders
and still evaluates answers, but progress is not persisted — appropriate for a shared
free-tier deployment.

---

## 7. Certificate generation

`src/ui/certificate.py` writes a minimal PDF 1.4 document:

- Catalog → Pages → Page → two Type1 fonts (Helvetica, Helvetica-Bold) → content stream.
- Text is drawn with absolute `Tm` positioning and WinAnsiEncoding.
- Byte offsets are recorded while objects are appended, then an `xref` table and `trailer`
  are emitted.
- Input is sanitised to Latin-1 so German umlauts in a learner name do not break the file.

The result is passed directly to `st.download_button`. An HTML fallback is also provided.

---

## 8. Deployment

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit Community Cloud: connect the GitHub repo, set the main file to `app.py`, add
optional secrets, deploy. `server.gatherUsageStats = false` in `.streamlit/config.toml`
keeps the demo telemetry-free.

---

## 9. Privacy & safety

- Microphone audio is processed only by the browser's SpeechRecognition service; the app
  stores the resulting text, not audio.
- No learner data leaves the machine unless an AI provider key is configured.
- AI prompts contain only the learner's sentence and the task metadata — no credentials,
  no personal profile.
- `data/` is gitignored.

---

## 10. Extension points

| Goal | Where to change |
|---|---|
| Add a scenario | Append a dict to `SCENARIOS` in `src/content/scenarios.py` |
| Add a theory mapping | Append to `theory.theory_map()` and `THEORY.md` |
| Add an AI provider | Add key/model entries and a caller in `src/ai/provider.py` |
| Persist beyond a demo | Replace `storage.py` with a hosted database, keeping the same function signatures |
| Add a teacher dashboard | New page reading `storage.get_progress()` and `get_recent_events()` |
| Add B1/C1 content | Extend CEFR tags and `i1_recommendation()` ordering |
