"""SM-2 spaced repetition scheduling (Ebbinghaus / behaviourist reinforcement).

The implementation follows the classic SuperMemo-2 algorithm closely enough
for a teaching demo: failed cards return to tomorrow, successful cards expand
their interval by the current easiness factor.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

RATINGS = {
    0: ("Again", "I forgot it completely"),
    3: ("Hard", "I remembered it with difficulty"),
    4: ("Good", "I remembered it after a moment"),
    5: ("Easy", "It was instant"),
}


def schedule(card: dict[str, Any], quality: int) -> dict[str, Any]:
    """Return an updated card dict after a review with ``quality`` in 0..5."""
    quality = max(0, min(5, int(quality)))
    repetitions = int(card.get("repetitions", 0))
    interval = int(card.get("interval", 0))
    ease = float(card.get("ease", 2.5))

    if quality < 3:
        repetitions = 0
        interval = 1
    else:
        repetitions += 1
        if repetitions == 1:
            interval = 1
        elif repetitions == 2:
            interval = 6
        else:
            interval = max(1, round(interval * ease))
        # SM-2 easiness adjustment, clamped at a minimum of 1.3
        adjustment = 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
        ease = max(1.3, ease + adjustment)

    due = date.today() + timedelta(days=interval)
    return {
        "ease": round(ease, 2),
        "interval": interval,
        "repetitions": repetitions,
        "due": due.isoformat(),
    }


def interval_label(card: dict[str, Any]) -> str:
    interval = int(card.get("interval", 0))
    if interval <= 1:
        return "tomorrow"
    if interval < 7:
        return f"in {interval} days"
    if interval < 30:
        return f"in {round(interval / 7)} weeks"
    return f"in {round(interval / 30)} months"
