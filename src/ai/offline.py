"""Deterministic, zero-cost feedback engine.

This is the default mode of DeutschFlow. It guarantees the app is useful on a
free Streamlit Cloud deployment with no API key, no network calls and no
account. Feedback is hint-first, encouraging, and produces Swain's
'noticing gap' by putting the model line next to the learner's attempt.
"""

from __future__ import annotations

from typing import Any

from src.core import theory


def evaluate(task: dict[str, Any], learner: str, scenario_title: str = "") -> dict[str, Any]:
    """Score an attempt and produce scaffolded feedback without any API."""
    learner = (learner or "").strip()
    target = task["target"]
    hints = theory.hints_for(task)
    missing = theory.missing_keywords(task, learner) if learner else list(task["keywords"])
    ratio = theory.similarity(target, learner) if learner else 0.0
    found_fraction = 1 - len(missing) / max(1, len(task["keywords"]))
    score = round(100 * (0.55 * ratio + 0.45 * found_fraction))

    if not learner:
        feedback = "No answer yet — that's fine. Look at hint 1 and try a short version first."
    else:
        feedback = theory.scaffold_message(score, missing, hints)

    if score >= 85:
        next_step = "Say the line once more out loud, then move to the speaking task."
    elif score >= 55:
        next_step = "Add the missing words and repeat the full sentence."
    else:
        next_step = "Reveal one more hint, rebuild the sentence, then try again."

    return {
        "score": score,
        "feedback": feedback,
        "better": target,
        "gap": theory.gap_note(target, learner),
        "missing": missing,
        "hints": hints,
        "next_step": next_step,
        "source": "offline (rule-based)",
    }
