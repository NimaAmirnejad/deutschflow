"""Real-world practice: the six-step learning loop for one scenario."""

from __future__ import annotations

import streamlit as st

from src.ai.provider import evaluate, provider_label
from src.content.scenarios import SCENARIO_BY_ID, SCENARIOS
from src.core import storage, theory
from src.ui.components import (
    apply_page,
    page_link,
    safe_rerun,
    score_badge,
    sidebar,
    speech_recorder,
    theory_note,
    tts_button,
)

apply_page("Real-World Practice", "💬")
storage.init_db()
sidebar()

with st.sidebar:
    st.divider()
    st.toggle("AI feedback (if a key is set)", value=True, key="use_ai")
    st.caption(f"Feedback engine: {provider_label()}")

st.title("Real-World Practice")
st.caption("One situation, six steps. Read it, hear it, build it, say it, review it.")

scenario_ids = [s["id"] for s in SCENARIOS]
selected = st.selectbox(
    "Choose a situation",
    scenario_ids,
    format_func=lambda sid: f"{SCENARIO_BY_ID[sid]['emoji']} {SCENARIO_BY_ID[sid]['title']} "
    f"({SCENARIO_BY_ID[sid]['cefr']})",
    key="scenario_select",
)
scenario = SCENARIO_BY_ID[selected]

if "revealed_hints" not in st.session_state:
    st.session_state.revealed_hints = {}
if "session_results" not in st.session_state:
    st.session_state.session_results = []

tab_watch, tab_learn, tab_write, tab_speak, tab_reflect = st.tabs(
    ["👀 Watch", "🧠 Learn", "✍️ Write", "🎤 Speak", "📈 Reflect"]
)

# ---------------------------------------------------------------------------
# 1. WATCH — Krashen's i+1 comprehensible input + listening
# ---------------------------------------------------------------------------
with tab_watch:
    st.subheader(f"{scenario['emoji']} {scenario['title']}")
    st.markdown(f"*{scenario['description']}*")
    st.caption(f"CEFR {scenario['cefr']} · graded one step above a beginner's independent level (i+1)")
    show_en = st.toggle("Show English translations", value=False, key="show_en")

    for line in scenario["dialogue"]:
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"**{line['speaker']}:** {line['de']}")
                if show_en:
                    st.caption(line["en"])
            with c2:
                tts_button(line["de"], "▶")

    st.markdown("**Survival phrases — say these exactly**")
    for phrase in scenario["survival"]:
        pc1, pc2 = st.columns([5, 1])
        pc1.markdown(f"• {phrase}")
        with pc2:
            tts_button(phrase, "▶")

    theory_note(
        "Krashen · Comprehensible Input + Affective Filter",
        "The dialogue is short, transactional and only slightly above your level. "
        "Nothing is timed and nothing is marked wrong here — the goal is to understand "
        "the pattern before you have to produce it.",
    )
    if st.button("✅ I have watched and understood the dialogue", width="stretch"):
        if storage.award_once("watch", scenario["id"], 5, "Dialogue watched"):
            st.toast("+5 XP · input understood")
        else:
            st.toast("Already recorded for this scenario")
        safe_rerun()

# ---------------------------------------------------------------------------
# 2. LEARN — survival vocabulary, feed the spaced-repetition deck
# ---------------------------------------------------------------------------
with tab_learn:
    st.subheader("Survival vocabulary")
    st.caption("These are the words that actually get you through the situation.")
    head = st.columns([3, 3, 4, 1, 1])
    for col, label in zip(head, ["German", "English", "Example", "Audio", "Deck"]):
        col.markdown(f"**{label}**")
    for item in scenario["vocab"]:
        c1, c2, c3, c4, c5 = st.columns([3, 3, 4, 1, 1])
        c1.markdown(item["de"])
        c2.markdown(item["en"])
        c3.caption(item.get("example", ""))
        with c4:
            tts_button(item["de"], "▶")
        with c5:
            if st.button("＋", key=f"add-{item['de']}", help="Add to review deck"):
                if storage.add_card(scenario["id"], item["de"], item["en"], item.get("example", "")):
                    st.toast(f"Added „{item['de']}“ to your deck")
                else:
                    st.toast("Already in your deck")
                safe_rerun()

    if st.button("Add all words to my review deck", width="stretch"):
        added = storage.seed_cards(scenario)
        st.toast(f"{added} new cards added · the rest were already there")
        safe_rerun()

    theory_note(
        "Ebbinghaus · Forgetting Curve (supporting layer)",
        "Words are not learned once. Cards you add here return on a spaced schedule "
        "(1 day → 6 days → expanding intervals) in Vocabulary & Grammar.",
    )

# ---------------------------------------------------------------------------
# 3. WRITE — Swain's output + Vygotsky's progressive scaffolding
# ---------------------------------------------------------------------------
with tab_write:
    st.subheader("Produce it in writing")
    task_ids = [t["id"] for t in scenario["tasks"]]
    tid = st.selectbox(
        "Task",
        task_ids,
        format_func=lambda x: next(t["prompt_en"] for t in scenario["tasks"] if t["id"] == x),
        key=f"task_select_{scenario['id']}",
    )
    task = next(t for t in scenario["tasks"] if t["id"] == tid)
    st.markdown(f"### {task['prompt_de']}")
    st.caption(task["prompt_en"])

    answer = st.text_area("Your German answer", key=f"write_{tid}", height=90, placeholder="Schreibe auf Deutsch …")

    st.markdown("**Need a hand? Reveal one hint at a time.**")
    hint_cols = st.columns(4)
    for i in range(theory.HINT_LEVELS):
        with hint_cols[i]:
            if st.button(f"💡 Hint {i + 1}", key=f"hint-{tid}-{i}", width="stretch"):
                st.session_state.revealed_hints[tid] = max(
                    st.session_state.revealed_hints.get(tid, 0), i + 1
                )
                safe_rerun()
    with hint_cols[3]:
        if st.button("👁 Model answer", key=f"model-{tid}", width="stretch"):
            st.session_state.revealed_hints[tid] = theory.HINT_LEVELS + 1
            safe_rerun()

    revealed = st.session_state.revealed_hints.get(tid, 0)
    hints = theory.hints_for(task)
    for i in range(min(revealed, theory.HINT_LEVELS)):
        st.info(f"**Hint {i + 1}:** {hints[i]}")
    if revealed > theory.HINT_LEVELS:
        st.success(f"**Model answer:** {task['target']}")

    if st.button("Check my answer", type="primary", width="stretch"):
        if not answer.strip():
            st.warning("Write a short attempt first — even a rough one is useful.")
        else:
            result = evaluate(task, answer, scenario["title"], use_ai=st.session_state.get("use_ai", True))
            score_badge(result["score"])
            st.markdown(f"**Feedback:** {result['feedback']}")
            st.markdown(f"**What you meant vs. what you said:** {result['gap']}")
            st.markdown(f"**A natural version:** {result['better']}")
            st.caption(f"Next step: {result['next_step']} · engine: {result['source']}")
            storage.update_progress(scenario["id"], "writing", result["score"], completed=True)
            if storage.award_once("task", tid, max(5, result["score"] // 10), "Writing task"):
                st.toast(f"+{max(5, result['score'] // 10)} XP · production recorded")
            st.session_state.session_results.append(
                {"task": tid, "skill": "writing", "score": result["score"]}
            )
            theory_note(
                "Vygotsky · Zone of Proximal Development",
                "You were offered hints before the answer. Scaffolding that sits just "
                "above independent ability is where learning actually happens.",
            )

# ---------------------------------------------------------------------------
# 4. SPEAK — browser speech recognition + Swain's noticing gap
# ---------------------------------------------------------------------------
with tab_speak:
    st.subheader("Say it out loud")
    st.caption("Chrome or Edge required for browser speech recognition. No microphone data leaves your device.")
    st.markdown(f"**Say:** {task['target']}")
    tts_button(task["target"], "▶ Hear it first")

    st.text_input("Speech transcript", key="speech_answer", placeholder="Your speech appears here, or type it yourself")
    speech_recorder(target_label="Speech transcript")

    if st.button("Check my speaking", type="primary", width="stretch"):
        spoken = st.session_state.get("speech_answer", "").strip()
        if not spoken:
            st.warning("Speak now, or type what you said in the box above.")
        else:
            speak_task = dict(task)
            speak_task["id"] = task["id"] + "-spoken"
            result = evaluate(speak_task, spoken, scenario["title"], use_ai=st.session_state.get("use_ai", True))
            score_badge(result["score"])
            st.markdown(f"**Feedback:** {result['feedback']}")
            st.markdown(f"**Noticing gap:** {result['gap']}")
            st.markdown(f"**Try saying:** {result['better']}")
            storage.update_progress(scenario["id"], "speaking", result["score"], completed=True)
            if storage.award_once("speak", speak_task["id"], max(5, result["score"] // 10), "Speaking task"):
                st.toast(f"+{max(5, result['score'] // 10)} XP · speaking recorded")
            st.session_state.session_results.append(
                {"task": speak_task["id"], "skill": "speaking", "score": result["score"]}
            )
            theory_note(
                "Swain · Comprehensible Output Hypothesis",
                "Speaking forces you to notice the difference between what you wanted to say "
                "and what actually came out. That noticing is the mechanism of learning.",
            )

# ---------------------------------------------------------------------------
# 5. REFLECT — feedback, progress and the next i+1 step
# ---------------------------------------------------------------------------
with tab_reflect:
    st.subheader("Reflect and move on")
    results = st.session_state.session_results
    if not results:
        st.info("Complete a writing or speaking task above to see your session summary.")
    else:
        for item in results[-6:]:
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"**{item['skill'].title()}** · {item['task']}")
            col2.markdown(f"**{item['score']}/100**")
        average = sum(r["score"] for r in results) / len(results)
        st.progress(average / 100)
        st.caption(f"Session average: {average:.0f}/100")

    rows = [r for r in storage.get_progress() if r["scenario_id"] == scenario["id"]]
    if rows:
        st.markdown("**Best scores in this scenario**")
        for row in rows:
            st.markdown(f"- {row['skill'].title()}: {row['best_score']:.0f}/100 · attempts: {row['attempts']}")

    cefr = storage.get_profile("cefr_level", "A1")
    completed = storage.completed_scenarios()
    next_scenario = theory.i1_recommendation(cefr, completed, SCENARIOS)
    st.success(
        f"**Next i+1 step:** {next_scenario['emoji']} {next_scenario['title']} "
        f"({next_scenario['cefr']}) — slightly beyond your current level."
    )
    theory_note(
        "Krashen · i+1",
        "Recommendation follows the next scenario just above your current competence, "
        "not the hardest one available. Challenge without overwhelm.",
    )
    page_link("pages/3_Progress.py", label="See your full progress dashboard →", icon="📊")
