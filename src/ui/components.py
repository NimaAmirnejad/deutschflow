"""Shared Streamlit UI building blocks."""

from __future__ import annotations

import json
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

from src.core import storage

PAGES = [
    ("app.py", "Home", "🏠"),
    ("pages/1_Real-World_Practice.py", "Real-World Practice", "💬"),
    ("pages/2_Vocabulary_and_Grammar.py", "Vocabulary & Grammar", "🃏"),
    ("pages/3_Progress.py", "Progress", "📊"),
    ("pages/4_CEFR_Assessment.py", "CEFR Check", "🎯"),
    ("pages/5_Theory_and_Research.py", "Theory & Research", "📚"),
]


def apply_page(title: str, icon: str = "🇩🇪") -> None:
    """Must be called before any other Streamlit command in each page."""
    st.set_page_config(page_title=f"{title} · DeutschFlow", page_icon=icon, layout="wide")


def render_html(html: str, height: int) -> None:
    """Embed raw HTML with the modern st.iframe API, with a legacy fallback."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:  # pragma: no cover - kept for older Streamlit versions
        components.html(html, height=height, scrolling=False)


def page_link(path: str, label: str, icon: str = "", **kwargs: Any) -> None:
    """Navigation link that also works when a page is run outside a full app."""
    try:
        st.page_link(path, label=label, icon=icon, **kwargs)
    except Exception:
        prefix = f"{icon} " if icon else ""
        st.markdown(f"[{prefix}{label}](/{path})")


def sidebar() -> None:
    """Consistent navigation, learner identity and live progress."""
    with st.sidebar:
        st.title("DeutschFlow")
        st.caption("Real-world German, one conversation at a time.")
        st.divider()
        for path, label, icon in PAGES:
            page_link(path, label, icon)
        st.divider()

        if "learner_name" not in st.session_state:
            st.session_state.learner_name = storage.get_profile("name", "Demo Learner")
        name = st.text_input("Your name", key="learner_name")
        storage.set_profile("name", (name or "Demo Learner").strip())

        xp = storage.get_total_xp()
        col1, col2 = st.columns(2)
        col1.metric("Total XP", xp)
        col2.metric("Streak", f"{storage.get_streak()} d")
        st.caption("100% local data · no account needed")


def tts_button(text: str, label: str = "▶ Hear it") -> None:
    """Browser-based German text-to-speech — free, no API."""
    js_text = json.dumps(text, ensure_ascii=True)
    html = f"""
    <div style="font-family: system-ui, sans-serif;">
      <button onclick="var u=new SpeechSynthesisUtterance({js_text});u.lang='de-DE';u.rate=0.88;speechSynthesis.speak(u);"
        style="background:#F1F8E9;color:#2E7D32;border:1px solid #C8E6C9;border-radius:8px;
               padding:6px 12px;cursor:pointer;font-size:13px;">{label}</button>
    </div>
    """
    render_html(html, 42)


def speech_recorder(lang: str = "de-DE", target_label: str = "Speech transcript") -> None:
    """Web Speech API recorder that writes the transcript into a Streamlit input.

    Chrome or Edge are required. If the browser blocks cross-frame access the
    transcript is still displayed in the widget so it can be copied manually.
    """
    html = f"""
    <div style="font-family:system-ui,sans-serif;border:1px solid #E0E0E0;border-radius:10px;padding:12px;">
      <button id="mic" style="background:#2E7D32;color:white;border:0;border-radius:8px;padding:8px 14px;cursor:pointer;">🎤 Start speaking</button>
      <button id="stop" style="background:#EEEEEE;color:#333;border:0;border-radius:8px;padding:8px 14px;cursor:pointer;margin-left:6px;">⏹ Stop</button>
      <div id="status" style="color:#666;font-size:12px;margin-top:10px;">Press start, then say the German sentence aloud.</div>
      <div id="final" style="font-size:15px;margin-top:6px;min-height:20px;"></div>
      <button id="copy" style="display:none;background:#F1F8E9;color:#2E7D32;border:1px solid #C8E6C9;border-radius:8px;padding:5px 10px;cursor:pointer;margin-top:6px;">Copy transcript</button>
    </div>
    <script>
    (function(){{
      var status = document.getElementById('status');
      var out = document.getElementById('final');
      var copyBtn = document.getElementById('copy');
      var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) {{
        status.textContent = 'Speech recognition is unavailable here. Use Chrome or Edge, or type your answer in the box above.';
        return;
      }}
      var rec = null;
      function deliver(text) {{
        out.textContent = text;
        copyBtn.style.display = 'inline-block';
        var target = null;
        var inputs = window.parent.document.querySelectorAll('input');
        for (var i = 0; i < inputs.length; i++) {{
          if (inputs[i].getAttribute('aria-label') === {json.dumps(target_label)}) {{ target = inputs[i]; }}
        }}
        if (target) {{
          var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
          setter.call(target, text);
          target.dispatchEvent(new Event('input', {{ bubbles: true }}));
          target.dispatchEvent(new Event('change', {{ bubbles: true }}));
          status.textContent = 'Transcript sent to your answer box.';
        }} else {{
          status.textContent = 'Copy the transcript below into your answer box.';
        }}
      }}
      document.getElementById('mic').onclick = function() {{
        rec = new SR();
        rec.lang = {json.dumps(lang)};
        rec.interimResults = true;
        rec.maxAlternatives = 1;
        rec.onstart = function() {{ status.textContent = 'Listening... speak now.'; }};
        rec.onresult = function(e) {{
          var full = '';
          for (var i = 0; i < e.results.length; i++) {{ full += e.results[i][0].transcript; }}
          out.textContent = full;
          if (e.results[e.results.length - 1].isFinal) {{ deliver(full.trim()); }}
        }};
        rec.onerror = function(e) {{ status.textContent = 'Audio error: ' + e.error; }};
        rec.onend = function() {{ status.textContent = 'Stopped. Press start to try again.'; }};
        rec.start();
      }};
      document.getElementById('stop').onclick = function() {{ if (rec) rec.stop(); }};
      copyBtn.onclick = function() {{
        if (navigator.clipboard) {{ navigator.clipboard.writeText(out.textContent); status.textContent = 'Copied!'; }}
      }};
    }})();
    </script>
    """
    render_html(html, 190)


def score_badge(score: int) -> None:
    if score >= 85:
        st.success(f"**{score}/100** · Excellent — that is real-world ready.")
    elif score >= 55:
        st.warning(f"**{score}/100** · Understandable. Add the missing pieces and retry.")
    else:
        st.info(f"**{score}/100** · Good effort. Use the hints and build it step by step.")


def theory_note(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div style="background:#F1F8E9;border-left:4px solid #2E7D32;border-radius:6px;
                    padding:12px 16px;margin:12px 0;font-size:14px;">
          <strong style="color:#2E7D32;">{title}</strong><br>{body}
        </div>
        """,
        unsafe_allow_html=True,
    )


def progress_bar(label: str, value: float, caption: str = "") -> None:
    st.markdown(f"**{label}**")
    st.progress(min(1.0, max(0.0, float(value))))
    if caption:
        st.caption(caption)


def safe_rerun() -> None:
    """Compatibility wrapper for Streamlit versions."""
    rerun = getattr(st, "rerun", None) or getattr(st, "experimental_rerun", None)
    if rerun:
        rerun()
