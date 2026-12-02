"""In-app pedagogical rationale — the theory made visible."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.core import theory
from src.ui.components import apply_page, sidebar, theory_note

apply_page("Theory & Research", "📚")
sidebar()

st.title("Theory & Research")
st.caption("Why every feature exists — mapped from educational theory to interface element.")

st.subheader("The three anchor theories")
for title, body in [
    (
        "🧩 Vygotsky · Sociocultural Theory / Zone of Proximal Development",
        "Learning occurs in the gap between what a learner can do independently and what "
        "they can achieve with guidance. The AI (or a model dialogue) acts as the *more "
        "knowledgeable other*. DeutschFlow implements this with three progressive hints "
        "before any model answer, and with scenario difficulty that follows the learner's "
        "XP and CEFR level.",
    ),
    (
        "💬 Krashen · Comprehensible Input (i+1) + Affective Filter",
        "Acquisition happens when learners understand input slightly above their current "
        "competence, and it is blocked by stress or fear of failure. Each scenario opens "
        "with a short transactional dialogue graded at i+1. There are no timers, no red "
        "failure screens and unlimited retries; the next scenario is recommended one step "
        "above the current level.",
    ),
    (
        "🗣️ Swain · Comprehensible Output Hypothesis",
        "Understanding input is not enough: learners must produce language to notice the "
        "gap between what they intended to say and what they actually said. Every scenario "
        "ends in a writing and a speaking task, followed by an explicit *you meant / you "
        "said* note and a natural reformulation.",
    ),
]:
    with st.container(border=True):
        st.markdown(f"### {title}")
        st.markdown(body)

st.subheader("Supporting layers")
st.markdown(
    """
- **Skinner · Behaviourism** — immediate feedback, XP, streaks and repeatable drills.
- **Ebbinghaus · Forgetting Curve** — SM-2 spaced repetition for survival vocabulary.
- **Mayer · Cognitive Theory of Multimedia Learning** — one task at a time, integrated
  text + audio, low extraneous load, calm visual design.
- **CEFR (Council of Europe)** — can-do descriptors used for the self-assessment and
  for grading the scenario content.
"""
)

st.subheader("Theory → feature → code")
st.dataframe(
    pd.DataFrame(theory.theory_map()),
    width="stretch",
    hide_index=True,
    column_config={
        "theory": "Theory",
        "idea": "Core idea",
        "feature": "Visible in the app",
        "code": "Implemented in",
    },
)

theory_note(
    "For your CV / viva",
    "You can demonstrate, not just claim, that the design is theory-driven: open any "
    "scenario, reveal hint 1 before the answer (Vygotsky), point to the graded dialogue "
    "(Krashen), then submit a wrong sentence and show the noticing-gap note (Swain). "
    "Every claim has a clickable UI element.",
)

st.subheader("References")
st.markdown(
    """
1. Vygotsky, L. S. (1978). *Mind in Society: The Development of Higher Psychological Processes*. Harvard University Press.
2. Krashen, S. D. (1981). *Second Language Acquisition and Second Language Learning*. Pergamon.
3. Krashen, S. D. (1982). *Principles and Practice in Second Language Acquisition*. Pergamon.
4. Swain, M. (1985). Communicative competence: Some roles of comprehensible input and comprehensible output in its development. In Gass, S. M. & Madden, C. G. (Eds.), *Input in Second Language Acquisition*. Newbury House.
5. Swain, M. (1995). Three functions of output in second language learning. In Cook, G. & Seidlhofer, B. (Eds.), *Principle and Practice in Applied Linguistics*. Oxford University Press.
6. Skinner, B. F. (1957). *Verbal Behavior*. Appleton-Century-Crofts.
7. Ebbinghaus, H. (1885/1913). *Memory: A Contribution to Experimental Psychology*. Teachers College.
8. Mayer, R. E. (2009). *Multimedia Learning* (2nd ed.). Cambridge University Press.
9. Council of Europe (2001). *Common European Framework of Reference for Languages: Learning, Teaching, Assessment*.
"""
)

st.caption("Full rationale, limitations and design decisions: see THEORY.md in the repository.")
