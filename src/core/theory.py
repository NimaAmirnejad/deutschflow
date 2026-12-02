"""Theory helpers: visible scaffolding, i+1 selection and output-gap feedback.

This module is the bridge between the pedagogical rationale in THEORY.md and
the actual behaviour of the app. Every function here exists because a theory
demanded it.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any

# Vygotsky: three hint levels before the model answer is revealed.
HINT_LEVELS = 3


def normalize(text: str) -> str:
    """Fold umlauts and punctuation so learner answers compare fairly."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def hints_for(task: dict[str, Any]) -> list[str]:
    """Progressive prompts: the scaffold is offered before the answer."""
    hints = list(task.get("hints", []))
    while len(hints) < HINT_LEVELS:
        hints.append(f"Try to include: {', '.join(task['keywords'])}.")
    return hints[:HINT_LEVELS]


def similarity(target: str, learner: str) -> float:
    return SequenceMatcher(None, normalize(target), normalize(learner)).ratio()


def missing_keywords(task: dict[str, Any], learner: str) -> list[str]:
    answer = normalize(learner)
    return [kw for kw in task["keywords"] if normalize(kw) not in answer]


def i1_recommendation(current_level: str, completed: set[str], scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    """Krashen's i+1: suggest the next scenario just above the learner's level."""
    order = {"A1": 0, "A2": 1, "B1": 2}
    target = min(order.get(current_level, 0) + 1, 2)
    candidates = [s for s in scenarios if s["id"] not in completed]
    if not candidates:
        return scenarios[-1]
    candidates.sort(key=lambda s: abs(order.get(s["cefr"], 0) - target))
    return candidates[0]


def gap_note(target: str, learner: str) -> str:
    """Swain's 'noticing gap': show what was meant next to what was produced."""
    return f"You meant: „{target}“ · You said: „{learner or '—'}“"


def scaffold_message(score: float, missing: list[str], hints: list[str]) -> str:
    """Encouraging, hint-first feedback (low affective filter + ZPD)."""
    if score >= 85:
        return "Strong production! You used the key expressions. Try saying it once more out loud with natural rhythm."
    if score >= 55:
        piece = ", ".join(f"„{m}“" for m in missing)
        return f"Good start — you are close. Add {piece if piece else 'a little more detail'}, then say the whole line again."
    return f"Let's build it step by step. First hint: {hints[0] if hints else 'Look at the model phrase and try again.'}"


def level_from_xp(xp: int) -> dict[str, Any]:
    """Map XP to a level and progress towards the next one."""
    level = xp // 200 + 1
    titles = ["Seedling", "Sprössling", "Wanderer", "Tandem Partner", "Fluent-ish", "AlltagsProfi"]
    title = titles[min(level - 1, len(titles) - 1)]
    into = xp % 200
    return {"level": level, "title": title, "into": into, "needed": 200, "next_at": (level) * 200}


def theory_map() -> list[dict[str, str]]:
    """Single source of truth used by the in-app Theory page and the docs."""
    return [
        {
            "theory": "Vygotsky · ZPD",
            "idea": "Learning happens just beyond independent ability, with a more knowledgeable other and scaffolding.",
            "feature": "Progressive hints (1-3) before the model answer; AI role-play partner; difficulty follows XP.",
            "code": "src/core/theory.py · hints_for() · src/ai/provider.py",
        },
        {
            "theory": "Krashen · i+1 Input",
            "idea": "Acquisition needs comprehensible input slightly above current competence.",
            "feature": "Graded A1/A2 dialogues, 'survival phrases', next-scenario recommendation.",
            "code": "src/content/scenarios.py · i1_recommendation()",
        },
        {
            "theory": "Krashen · Affective Filter",
            "idea": "Stress and fear of failure block acquisition.",
            "feature": "No red failure screens, unlimited retries, encouraging hint-first feedback.",
            "code": "src/core/theory.py · scaffold_message()",
        },
        {
            "theory": "Swain · Output Hypothesis",
            "idea": "Production forces noticing of the gap between intended and actual language.",
            "feature": "Writing + speaking tasks, 'you meant / you said' gap note, audio replay.",
            "code": "src/ai/offline.py · gap_note()",
        },
        {
            "theory": "Skinner · Reinforcement",
            "idea": "Immediate feedback and reinforcement strengthen correct behaviour.",
            "feature": "Instant score, XP, streaks, badges, repetition drills.",
            "code": "src/core/storage.py · award_once()",
        },
        {
            "theory": "Ebbinghaus · Forgetting Curve",
            "idea": "Review must be spaced to counteract forgetting.",
            "feature": "SM-2 flashcard scheduler with due-date queue.",
            "code": "src/core/srs.py",
        },
        {
            "theory": "Mayer · Multimedia Learning",
            "idea": "Words + pictures/audio are learned better than words alone; avoid extraneous load.",
            "feature": "Compact cards, one task at a time, integrated audio and text, clean theme.",
            "code": "src/ui/components.py · .streamlit/config.toml",
        },
    ]
