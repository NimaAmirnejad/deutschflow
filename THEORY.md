# Theoretical Foundations of DeutschFlow

> Educational Technology Master's Project — design rationale

This document explains **why** DeutschFlow is built the way it is. The app is not a
collection of features with a theory section bolted on; each interaction is derived from a
specific construct and is traceable to code (see the mapping table at the end).

---

## 1. Positioning: why these three theories?

Language learning apps often fall into one of two traps:

1. **Transmission model** — present vocabulary, test recall, repeat. Efficient for
   recognition, weak for real-world use.
2. **Immersion-only model** — throw the learner into authentic content. Rich input, but
   high anxiety and little scaffolding for a beginner.

DeutschFlow combines three theories that address complementary mechanisms:

| Mechanism | Theory | Design answer |
|---|---|---|
| **Meaningful input** | Krashen | Graded, transactional dialogues at i+1 |
| **Guided participation** | Vygotsky | Progressive hints and adaptive next steps |
| **Production & noticing** | Swain | Mandatory writing/speaking with gap feedback |

The combination is deliberately *social-constructivist with a cognitive-affitive layer and
an output mechanism*. Behaviourist techniques (drills, immediate feedback, spaced review)
are used as a **micro-instructional layer**, not as the core philosophy — they support
automaticity after meaning has been established.

---

## 2. Vygotsky: Zone of Proximal Development and scaffolding

**Construct.** The ZPD is the distance between what a learner solves independently and
what they can solve with guidance from a *more knowledgeable other* (MKO). Instruction
that targets this zone drives development; instruction that stays below it wastes time.

**Operationalisation in DeutschFlow**

- The AI tutor / model dialogue is the MKO. It never simply dumps the answer.
- `theory.hints_for()` exposes exactly three hint levels. Hint 1 reframes the task, hint 2
  supplies a partial clue, hint 3 is close to the full answer. The model answer is a
  separate, explicit step.
- The hint-first order is enforced by the UI: buttons reveal hints one at a time; the
  learner chooses how much support they need. This is *fading scaffolding* — support is
  contingent, not mandatory.
- `theory.i1_recommendation()` and the XP/CEFR level gate which scenario comes next, so
  the learner stays in the zone rather than being pushed into material they cannot use.

**Design decision.** Hints are not penalised. In a ZPD view, asking for help is evidence
of engagement, not failure. XP is awarded for the completed production task regardless of
how many hints were revealed.

**Implementation:** `src/core/theory.py` (`hints_for`, `i1_recommendation`,
`level_from_xp`), `pages/1_Real-World_Practice.py` (Write tab).

---

## 3. Krashen: Comprehensible Input and the Affective Filter

**Constructs.** The *Input Hypothesis* states that acquisition progresses when the learner
receives comprehensible input at **i+1** — slightly beyond current competence. The
*Affective Filter Hypothesis* states that motivation, anxiety and self-confidence regulate
how much input actually reaches the language acquisition device. Low anxiety and high
motivation lower the filter; stress raises it and blocks acquisition.

**Operationalisation**

- Every scenario opens with a 6–8 line dialogue built around a single transactional goal.
  The language is graded (A1 for the first four, A2 for the last three) and uses high-frequency
  chunks ("Ich hätte gern …", "Kannst du mir helfen?", "Wie hoch ist …?").
- Translation is available on demand but hidden by default. This respects comprehensibility
  without turning the dialogue into a translation exercise.
- There are **no timers, no public failure states and no leaderboards**. Feedback uses
  encouraging language and a progress bar rather than a red cross.
- Audio is available for every line via browser TTS. Hearing the phrase while reading it
  gives a second, multimodal input channel (see Mayer below).
- After each unit the app recommends the next scenario one step above the current level
  instead of the hardest available one.

**Design decision.** The dialogues are *transactional rather than literary*. Real-world
usefulness is the product pitch, and transactional language is both more transferable and
more tractable at A1–A2.

**Implementation:** `src/content/scenarios.py` (`dialogue`, `survival`),
`src/core/theory.py` (`scaffold_message`, `i1_recommendation`), `src/ui/components.py`
(`tts_button`, `theory_note`).

---

## 4. Swain: the Output Hypothesis

**Construct.** Swain argues that comprehensible input is necessary but insufficient.
Producing language pushes learners to move from semantic to syntactic processing and makes
them **notice the gap** between what they want to say and what they can say. Output also
functions as hypothesis testing and as metalinguistic reflection.

**Operationalisation**

- Every scenario has three production tasks, at least one writing and one speaking task.
- The learner cannot pass a unit by only reading; the Reflect tab stays empty until a
  production task is submitted.
- Feedback always includes `gap_note()` — *"You meant: … · You said: …"*. This is a direct
  implementation of noticing.
- The speaking task uses the browser's speech recogniser, which makes the gap especially
  visible: the learner sees exactly which words the machine understood.
- A natural reformulation is provided *after* the attempt, so output comes before input
  correction — the reverse of a transmission-style lesson.

**Design decision.** Scoring is generous for communicative success rather than grammatical
perfection. In Swain's framework the *attempt plus noticing* is the learning event; harsh
penalisation would raise Krashen's affective filter and suppress future output.

**Implementation:** `src/ai/offline.py` (`evaluate`, `gap_note` via `src/core/theory.py`),
`src/ai/provider.py` (same pedagogy encoded in the system prompt).

---

## 5. Supporting layers

### 5.1 Behaviourism — reinforcement and automaticity

Skinner's operant conditioning and the broader behaviourist tradition justify immediate
feedback and repetition. DeutschFlow uses XP, day streaks, best-score tracking and quick
 Grammar drills. These are **micro-strategies**: they build automaticity and motivation,
but they are not allowed to define the pedagogy. A learner is never rewarded for producing
meaningless sentences.

### 5.2 Ebbinghaus — spaced repetition

The forgetting curve shows that retention decays unless review is distributed. `src/core/srs.py`
implements SM-2: a failed card returns tomorrow, a first success after one day, a second
after six days, and later intervals expand by the easiness factor. Vocabulary is reviewed
in the *Vocabulary & Grammar* page rather than buried in a scenario.

### 5.3 Mayer — multimedia learning

Mayer's Cognitive Theory of Multimedia Learning argues that people learn better from words
plus pictures/audio than from words alone, provided extraneous load is low. DeutschFlow
keeps one task per screen, pairs every dialogue line with audio, uses a restrained green
theme, and avoids decorative animation. The scroll-free card layout respects limited
working memory.

### 5.4 CEFR — can-do descriptors

The Council of Europe's CEFR provides the common metric. Content is tagged A1/A2, and the
self-assessment uses adapted can-do statements. This gives the portfolio demo a recognised
external frame of reference.

---

## 6. Theory → feature → code mapping

| Theory / construct | Design decision | Where it lives |
|---|---|---|
| Vygotsky · ZPD | Three progressive hints before model answer | `src/core/theory.py::hints_for`, Practice/Write |
| Vygotsky · MKO | AI tutor / model dialogue as guide | `src/ai/provider.py`, `src/ai/offline.py` |
| Vygotsky · fading | Learner chooses how much scaffold to reveal | Practice/Write hint buttons |
| Krashen · i+1 | Graded A1/A2 dialogues and next-scenario recommendation | `src/content/scenarios.py`, `theory.i1_recommendation` |
| Krashen · affective filter | No timers/failure states, encouraging hint-first feedback | `theory.scaffold_message`, UI components |
| Krashen · input | TTS audio paired with text | `src/ui/components.py::tts_button` |
| Swain · output | Mandatory writing and speaking tasks | Practice/Write, Practice/Speak |
| Swain · noticing gap | "You meant / You said" note | `theory.gap_note`, `src/ai/offline.py` |
| Skinner · reinforcement | XP, streaks, best scores, instant scoring | `src/core/storage.py::award_once` |
| Ebbinghaus · spacing | SM-2 due-date queue | `src/core/srs.py`, Vocabulary page |
| Mayer · multimedia | One task per view, text+audio, low-load theme | `src/ui/components.py`, `.streamlit/config.toml` |
| CEFR · can-do | Self-assessment and content tagging | `src/content/scenarios.py::CEFR_ASSESSMENT` |

---

## 7. Measurement and evidence of learning

For a demo, the app records:

- **Behavioural trace** — events table (watch, task, speak, drill, review, assessment) with
  timestamps and XP.
- **Performance** — best score per scenario and skill, number of attempts.
- **Self-report** — CEFR can-do assessment.
- **Retention proxy** — card repetitions and mastered-card count.

This is intentionally modest. It is enough to demonstrate a learning-analytics loop
without claiming validated learning outcomes.

---

## 8. Critical reflection / limitations

- Self-assessment is subjective; a validated placement test would be needed for research use.
- Speech recognition accuracy varies by accent, microphone and browser; it is a practice
  aid, not an assessor.
- The three anchor theories are complementary rather than mutually exclusive; the design
  does not claim to *prove* any of them. It operationalises them.
- Spaced repetition works best with a persistent database; Streamlit Cloud's ephemeral
  filesystem limits longitudinal use in the free tier.
- The AI adapter can produce imperfect feedback; the offline fallback is deterministic and
  auditable, which is valuable for a research demo.

---

## 9. References

1. Vygotsky, L. S. (1978). *Mind in Society: The Development of Higher Psychological Processes*. Harvard University Press.
2. Krashen, S. D. (1981). *Second Language Acquisition and Second Language Learning*. Pergamon.
3. Krashen, S. D. (1982). *Principles and Practice in Second Language Acquisition*. Pergamon.
4. Swain, M. (1985). Communicative competence: Some roles of comprehensible input and comprehensible output in its development. In S. M. Gass & C. G. Madden (Eds.), *Input in Second Language Acquisition* (pp. 235–253). Newbury House.
5. Swain, M. (1995). Three functions of output in second language learning. In G. Cook & B. Seidlhofer (Eds.), *Principle and Practice in Applied Linguistics* (pp. 125–144). Oxford University Press.
6. Skinner, B. F. (1957). *Verbal Behavior*. Appleton-Century-Crofts.
7. Ebbinghaus, H. (1885/1913). *Memory: A Contribution to Experimental Psychology*. Teachers College, Columbia University.
8. Mayer, R. E. (2009). *Multimedia Learning* (2nd ed.). Cambridge University Press.
9. Council of Europe (2001). *Common European Framework of Reference for Languages: Learning, Teaching, Assessment*. Cambridge University Press.
