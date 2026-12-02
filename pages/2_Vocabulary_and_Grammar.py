"""Spaced-repetition flashcards and micro grammar drills."""

from __future__ import annotations

import streamlit as st

from src.content.scenarios import SCENARIO_BY_ID, SCENARIOS
from src.core import srs, storage
from src.ui.components import apply_page, safe_rerun, sidebar, theory_note, tts_button

apply_page("Vocabulary & Grammar", "🃏")
storage.init_db()
sidebar()

st.title("Vocabulary & Grammar")
st.caption("Short, frequent, spaced. This is the reinforcement layer that makes the words stick.")

stats = storage.card_stats()
m1, m2, m3 = st.columns(3)
m1.metric("Cards in deck", stats["total"])
m2.metric("Due today", stats["due"])
m3.metric("Mastered", stats["mastered"])

st.divider()
st.subheader("Today's review queue")
cards = storage.get_due_cards(limit=30)

if "review_index" not in st.session_state:
    st.session_state.review_index = 0

if not cards:
    st.success("Nothing due right now — come back tomorrow. Add words from a scenario to build your deck.")
else:
    index = st.session_state.review_index % len(cards)
    card = cards[index]
    st.caption(f"Card {index + 1} of {len(cards)} · from {SCENARIO_BY_ID.get(card['scenario_id'], {}).get('title', 'your deck')}")
    with st.container(border=True):
        st.markdown(f"### {card['front']}")
        tts_button(card["front"], "▶ Hear it")
        if st.checkbox("Show the answer", key=f"flip-{card['id']}"):
            st.markdown(f"**{card['back']}**")
            if card["example"]:
                st.caption(card["example"])
    st.markdown("**How well did you remember it?**")
    cols = st.columns(4)
    for quality, col in zip([0, 3, 4, 5], cols):
        with col:
            label = srs.RATINGS[quality][0]
            if st.button(label, key=f"rate-{card['id']}-{quality}", width="stretch"):
                updated = srs.schedule(card, quality)
                storage.update_card(
                    card["id"], updated["ease"], updated["interval"], updated["repetitions"], updated["due"]
                )
                st.session_state.review_index = index + 1
                st.toast(f"Next review: {srs.interval_label(updated)}")
                if quality >= 3:
                    storage.add_xp(2, "review", f"card-{card['id']}")
                safe_rerun()

    theory_note(
        "Skinner + Ebbinghaus · Reinforcement & spacing",
        "Immediate self-rating gives instant feedback; the SM-2 scheduler expands the gap "
        "between reviews as memory strengthens. Failed cards return tomorrow.",
    )

st.divider()
st.subheader("Add a card yourself")
with st.form("add_card_form"):
    sid = st.selectbox(
        "Scenario",
        [s["id"] for s in SCENARIOS],
        format_func=lambda x: f"{SCENARIO_BY_ID[x]['emoji']} {SCENARIO_BY_ID[x]['title']}",
    )
    front = st.text_input("German")
    back = st.text_input("English")
    example = st.text_input("Example sentence (optional)")
    submitted = st.form_submit_button("Add to deck")
    if submitted:
        if front.strip() and back.strip():
            if storage.add_card(sid, front.strip(), back.strip(), example.strip()):
                st.toast("Card added")
                safe_rerun()
            else:
                st.warning("That card is already in your deck.")
        else:
            st.warning("Add both the German and the English.")

st.divider()
st.subheader("Grammar micro-drill")
st.caption("One point per situation — the minimum you need to act, not a full grammar book.")
drill_sid = st.selectbox(
    "Situation",
    [s["id"] for s in SCENARIOS],
    format_func=lambda x: f"{SCENARIO_BY_ID[x]['emoji']} {SCENARIO_BY_ID[x]['title']}",
    key="drill_sid",
)
drill_scenario = SCENARIO_BY_ID[drill_sid]
grammar = drill_scenario["grammar"]
drill = drill_scenario["drill"]

st.markdown(f"**{grammar['title']}**")
st.caption(grammar["rule"])
for example in grammar["examples"]:
    st.markdown(f"- {example}")

with st.container(border=True):
    st.markdown(f"### {drill['sentence']}")
    choice = st.radio("Choose the missing word", drill["options"], key=f"drill-{drill_sid}", horizontal=True)
    if st.button("Check answer", key=f"check-drill-{drill_sid}", width="stretch"):
        if choice == drill["answer"]:
            st.success(f"Correct! {drill['why']}")
            if storage.award_once("drill", drill_sid, 4, "Grammar drill"):
                st.toast("+4 XP · grammar point mastered")
        else:
            st.info(f"Not quite. The answer is **{drill['answer']}**. {drill['why']}")
