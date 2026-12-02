"""DeutschFlow — home page.

A theory-grounded, free, real-world German practice app for A1-A2 learners.
Run with:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from src.content.scenarios import SCENARIOS
from src.core import storage
from src.ui.components import apply_page, page_link, sidebar

apply_page("Real-World German", "🇩🇪")
storage.init_db()
sidebar()

st.markdown(
    """
    <style>
      .hero { background: linear-gradient(135deg, #E8F5E9, #FFFFFF); padding: 34px 32px;
              border-radius: 16px; border: 1px solid #C8E6C9; }
      .hero h1 { color:#1B5E20; font-size: 42px; margin-bottom: 6px; }
      .hero p  { font-size: 18px; color:#333; max-width: 760px; }
      .pill { display:inline-block; background:#2E7D32; color:white; border-radius:20px;
              padding:5px 12px; font-size:12px; margin:4px 6px 4px 0; }
      .card { background:#F8FBF8; border:1px solid #E0E0E0; border-radius:12px;
              padding:16px; height:100%; }
      .card h4 { color:#1B5E20; margin:0 0 8px 0; }
      .card p { font-size:13px; color:#444; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.container():
    st.markdown(
        """
        <div class="hero">
          <h1>DeutschFlow 🇩🇪</h1>
          <p><strong>Real-world German, one conversation at a time.</strong><br>
          Not textbook drills in isolation — practice the exact conversations you need
          to order, buy, work, ask, book and fill in forms.</p>
          <div>
            <span class="pill">CEFR A1–A2</span>
            <span class="pill">7 real-life scenarios</span>
            <span class="pill">Reading · Writing · Listening · Speaking</span>
            <span class="pill">Free & open source</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")
c1, c2, c3 = st.columns(3)
with c1:
    page_link("pages/1_Real-World_Practice.py", label="Start a scenario", icon="💬", width="stretch")
with c2:
    page_link("pages/2_Vocabulary_and_Grammar.py", label="Review my words", icon="🃏", width="stretch")
with c3:
    page_link("pages/4_CEFR_Assessment.py", label="Check my level", icon="🎯", width="stretch")

st.divider()
st.subheader("Why it works — three theories, visible in the product")
t1, t2, t3 = st.columns(3)
with t1:
    st.markdown(
        """
        <div class="card">
          <h4>🧩 Vygotsky · ZPD</h4>
          <p>The AI partner works just beyond your current ability. Hints appear
          <em>before</em> answers, so you are guided rather than corrected.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with t2:
    st.markdown(
        """
        <div class="card">
          <h4>💬 Krashen · i+1 & affect</h4>
          <p>Short, graded dialogues sit one step above your level. No red failure
          screens, unlimited retries — your confidence stays online.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with t3:
    st.markdown(
        """
        <div class="card">
          <h4>🗣️ Swain · Output</h4>
          <p>You must actually produce German. A "you meant / you said" note makes
          the gap visible — the same gap you notice in a real conversation.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()
st.subheader("Pick a situation you will actually run into")
cols = st.columns(4)
for index, scenario in enumerate(SCENARIOS):
    with cols[index % 4]:
        with st.container(border=True):
            st.markdown(f"### {scenario['emoji']} {scenario['title']}")
            st.caption(f"{scenario['cefr']} · {scenario['tagline']}")
            st.markdown(
                f"<span class='pill'>{len(scenario['dialogue'])} lines</span>"
                f"<span class='pill'>{len(scenario['vocab'])} words</span>",
                unsafe_allow_html=True,
            )

st.divider()
st.subheader("The practice loop")
loop_cols = st.columns(5)
for i, (icon, title, text) in enumerate(
    [
        ("👀", "Watch", "Read + hear a graded dialogue"),
        ("🧠", "Learn", "Survival phrases & flashcards"),
        ("✍️", "Write", "Guided production with hints"),
        ("🎤", "Speak", "Browser speech recognition"),
        ("📈", "Review", "Gap feedback, XP, spaced cards"),
    ]
):
    with loop_cols[i]:
        st.markdown(f"**{icon} {title}**")
        st.caption(text)

st.info(
    "Runs entirely free on Streamlit Community Cloud. AI feedback is optional — "
    "add an OpenAI, Gemini or Groq key to .streamlit/secrets.toml for richer, "
    "personalised feedback; otherwise the built-in rule-based tutor takes over.",
    icon="🔑",
)

st.caption("DeutschFlow · Educational Technology Master's Project · MIT licensed")
