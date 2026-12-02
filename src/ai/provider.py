"""Optional AI adapter with automatic, silent fallback to the offline engine.

Supported providers (all optional):
  * OpenAI        — OPENAI_API_KEY  (default model: gpt-4o-mini)
  * Google Gemini — GEMINI_API_KEY  (default model: gemini-2.0-flash)
  * Groq          — GROQ_API_KEY    (default model: llama-3.3-70b-versatile)

Set AI_PROVIDER to "auto" (default), one of the names above, or "offline".
Keys can be provided as environment variables or in .streamlit/secrets.toml.
Only Python's standard library is used — no extra dependencies.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from src.ai import offline

KEY_MAP = {
    "openai": "OPENAI_API_KEY",
    "gemini": "GEMINI_API_KEY",
    "groq": "GROQ_API_KEY",
}
MODEL_MAP = {
    "openai": ("OPENAI_MODEL", "gpt-4o-mini"),
    "gemini": ("GEMINI_MODEL", "gemini-2.0-flash"),
    "groq": ("GROQ_MODEL", "llama-3.3-70b-versatile"),
}
TIMEOUT = 20


def _secret(name: str) -> str:
    """Read a secret from Streamlit secrets first, then the environment."""
    try:
        import streamlit as st

        value = st.secrets.get(name, "")
        if value:
            return str(value)
    except Exception:
        pass
    return os.getenv(name, "")


def active_provider() -> str:
    preference = (_secret("AI_PROVIDER") or "auto").strip().lower()
    if preference == "offline":
        return "offline"
    if preference in KEY_MAP:
        return preference if _secret(KEY_MAP[preference]) else "offline"
    for name in ("openai", "gemini", "groq"):
        if _secret(KEY_MAP[name]):
            return name
    return "offline"


def provider_label() -> str:
    provider = active_provider()
    return "Offline rule-based (free)" if provider == "offline" else f"{provider.title()} AI"


def _model(provider: str) -> str:
    env_key, default = MODEL_MAP[provider]
    return _secret(env_key) or default


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> dict[str, Any] | None:
    body = json.dumps(payload).encode("utf-8")
    all_headers = {"Content-Type": "application/json", **headers}
    request = urllib.request.Request(url, data=body, headers=all_headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, OSError):
        return None


def _extract_json(text: str) -> dict[str, Any] | None:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.lstrip().startswith("json"):
            text = text.lstrip()[4:]
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        parsed = json.loads(text[start : end + 1])
        return parsed if isinstance(parsed, dict) else None
    except ValueError:
        return None


SYSTEM_PROMPT = """You are a supportive German tutor for adult A1-A2 learners in a real-world survival app.
Pedagogy: Vygotsky — give ONE small hint before revealing an answer; Krashen — keep the affective filter low, never harsh; Swain — show the gap between what the learner meant and what they actually wrote.
Reply with ONLY a JSON object with exactly these keys:
{"score": <integer 0-100>, "feedback": <max 40 words, encouraging, hint-first>, "better_version": <the natural target sentence>, "gap": <one short 'You meant / You said' line>, "next_step": <one concrete next action>}"""


def _user_prompt(task: dict[str, Any], learner: str, scenario_title: str) -> str:
    return (
        f"Scenario: {scenario_title}\n"
        f"Task: {task['prompt_en']}\n"
        f"Target answer: {task['target']}\n"
        f"Key expressions: {', '.join(task['keywords'])}\n"
        f"Learner wrote/said: {learner}\n"
        "Score generously for communicative success, not perfect grammar."
    )


def _ask_openai(task: dict[str, Any], learner: str, scenario_title: str) -> dict[str, Any] | None:
    payload = {
        "model": _model("openai"),
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _user_prompt(task, learner, scenario_title)},
        ],
    }
    data = _post_json(
        "https://api.openai.com/v1/chat/completions",
        payload,
        {"Authorization": f"Bearer {_secret(KEY_MAP['openai'])}"},
    )
    if not data:
        return None
    try:
        return _extract_json(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError):
        return None


def _ask_groq(task: dict[str, Any], learner: str, scenario_title: str) -> dict[str, Any] | None:
    payload = {
        "model": _model("groq"),
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _user_prompt(task, learner, scenario_title)},
        ],
    }
    data = _post_json(
        "https://api.groq.com/openai/v1/chat/completions",
        payload,
        {"Authorization": f"Bearer {_secret(KEY_MAP['groq'])}"},
    )
    if not data:
        return None
    try:
        return _extract_json(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError):
        return None


def _ask_gemini(task: dict[str, Any], learner: str, scenario_title: str) -> dict[str, Any] | None:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{_model('gemini')}:generateContent?key={_secret(KEY_MAP['gemini'])}"
    )
    payload = {
        "contents": [{"parts": [{"text": SYSTEM_PROMPT + "\n\n" + _user_prompt(task, learner, scenario_title)}]}],
        "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json"},
    }
    data = _post_json(url, payload, {})
    if not data:
        return None
    try:
        return _extract_json(data["candidates"][0]["content"]["parts"][0]["text"])
    except (KeyError, IndexError, TypeError):
        return None


CALLERS = {"openai": _ask_openai, "gemini": _ask_gemini, "groq": _ask_groq}


def evaluate(
    task: dict[str, Any],
    learner: str,
    scenario_title: str = "",
    use_ai: bool = True,
) -> dict[str, Any]:
    """Evaluate an attempt. Always returns a result, online or offline."""
    result = offline.evaluate(task, learner, scenario_title)
    if not use_ai:
        return result

    provider = active_provider()
    if provider == "offline":
        return result

    data = CALLERS[provider](task, learner, scenario_title)
    if not data:
        return result

    try:
        score = max(0, min(100, int(float(data.get("score", result["score"])))))
    except (TypeError, ValueError):
        score = result["score"]

    result.update(
        {
            "score": score,
            "feedback": str(data.get("feedback") or result["feedback"]),
            "better": str(data.get("better_version") or result["better"]),
            "gap": str(data.get("gap") or result["gap"]),
            "next_step": str(data.get("next_step") or result["next_step"]),
            "source": f"{provider.title()} (AI)",
        }
    )
    return result
