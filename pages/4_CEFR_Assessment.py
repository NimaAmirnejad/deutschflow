"""CEFR-aligned self-assessment that seeds the learner model."""

from __future__ import annotations

import streamlit as st

from src.content.scenarios import CEFR_ASSESSMENT, SCENARIOS
from src.core import storage, theory
from src.ui.components import apply_page, page_link, sidebar, theory_note

apply_page("CEFR Check", "🎯")
storage.init_db()
sidebar()

st.title("Where are you now?")
st.caption("A short can-do self-check. It sets your starting level and the next i+1 recommendation.")
st.info("Answer honestly — there is no pass or fail. You can retake it any time.", icon="💡")

WEIGHTS = {"Yes, I can": 2, "Somewhat": 1, "Not yet": 0}
LEVELS = list(WEIGHTS.keys())

with st.form("cefr_form"):
    for i, item in enumerate(CEFR_ASSESSMENT):
        st.markdown(f"**{i + 1}. {item['text']}**")
        st.caption(f"CEFR {item['level']}")
        st.radio("Your answer", LEVELS, key=f"cefr_{i}", horizontal=True, label_visibility="collapsed")
        if i < len(CEFR_ASSESSMENT) - 1:
            st.divider()
    submitted = st.form_submit_button("Show my level", type="primary", width="stretch")

if submitted:
    a1 = sum(WEIGHTS[st.session_state[f"cefr_{i}"]] for i, item in enumerate(CEFR_ASSESSMENT) if item["level"] == "A1")
    a2 = sum(WEIGHTS[st.session_state[f"cefr_{i}"]] for i, item in enumerate(CEFR_ASSESSMENT) if item["level"] == "A2")
    if a2 >= 8:
        level = "A2 (solid)"
    elif a2 >= 5:
        level = "A2"
    elif a1 >= 6:
        level = "A1"
    else:
        level = "A1 (starting)"

    storage.set_profile("cefr_level", level)
    storage.set_profile("cefr_score", f"A1 {a1}/10 · A2 {a2}/10")
    if storage.award_once("assessment", "cefr", 10, "CEFR self-check"):
        st.toast("+10 XP · learner model updated")

    st.success(f"### Your estimated level: {level}")
    st.caption(f"Self-assessment score — A1: {a1}/10 · A2: {a2}/10 (based on 10 can-do statements)")
    next_scenario = theory.i1_recommendation(level.split()[0], storage.completed_scenarios(), SCENARIOS)
    st.markdown(
        f"**Recommended first scenario:** {next_scenario['emoji']} {next_scenario['title']} "
        f"— {next_scenario['tagline']}"
    )
    theory_note(
        "Vygotsky · Starting inside the ZPD",
        "The recommendation places you one step beyond what you can already do alone. "
        "Too easy and there is no growth; too hard and the affective filter rises.",
    )
    page_link("pages/1_Real-World_Practice.py", label="Go to my recommended scenario →", icon="💬")

current = storage.get_profile("cefr_level", "")
if current:
    st.caption(f"Saved level: **{current}** · {storage.get_profile('cefr_score', '')}")
