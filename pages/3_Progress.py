"""Learning analytics dashboard and certificate export."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.content.scenarios import SCENARIO_BY_ID, SCENARIOS
from src.core import storage, theory
from src.ui.certificate import build_certificate_html, build_certificate_pdf, certificate_filename
from src.ui.components import apply_page, progress_bar, safe_rerun, sidebar, theory_note

apply_page("Progress", "📊")
storage.init_db()
sidebar()

st.title("Your Progress")
st.caption("Evidence of learning — XP, streaks, skill growth and a shareable certificate.")

xp = storage.get_total_xp()
level = theory.level_from_xp(xp)
streak = storage.get_streak()
cefr = storage.get_profile("cefr_level", "A1 (self-assessed)")
name = st.session_state.get("learner_name") or storage.get_profile("name", "Demo Learner")
completed = storage.completed_scenarios()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total XP", xp)
c2.metric("Level", f"{level['level']} · {level['title']}")
c3.metric("Day streak", f"{streak} days")
c4.metric("Scenarios completed", f"{len(completed)} / {len(SCENARIOS)}")
progress_bar(
    f"Progress to level {level['level'] + 1}",
    level["into"] / level["needed"],
    f"{level['into']} / {level['needed']} XP",
)

st.divider()
st.subheader("Skill growth")
rows = storage.get_progress()
skill_scores: dict[str, float] = {}
for row in rows:
    skill_scores[row["skill"]] = max(skill_scores.get(row["skill"], 0), float(row["best_score"]))

reading_estimate = min(100, len(completed) * 16)
listening_estimate = min(100, len(completed) * 14)
for skill, label, value in [
    ("reading", "Reading (graded dialogues)", reading_estimate),
    ("listening", "Listening (audio + TTS)", listening_estimate),
    ("writing", "Writing (guided production)", skill_scores.get("writing", 0)),
    ("speaking", "Speaking (speech recognition)", skill_scores.get("speaking", 0)),
]:
    with st.container(border=True):
        progress_bar(label, value / 100, f"{value:.0f}/100")

theory_note(
    "Why scores are shown as growth, not grades",
    "Krashen's affective filter: public failure raises anxiety and blocks acquisition. "
    "The dashboard shows progress and best attempts, never a red fail state.",
)

st.divider()
st.subheader("Scenario coverage")
table = []
for scenario in SCENARIOS:
    srows = [r for r in rows if r["scenario_id"] == scenario["id"]]
    best = max((r["best_score"] for r in srows), default=0)
    table.append(
        {
            "Situation": f"{scenario['emoji']} {scenario['title']}",
            "Level": scenario["cefr"],
            "Status": "Completed" if scenario["id"] in completed else "Not started",
            "Best score": f"{best:.0f}" if srows else "—",
            "Attempts": sum(r["attempts"] for r in srows),
        }
    )
st.dataframe(pd.DataFrame(table), width="stretch", hide_index=True)

st.subheader("Recent activity")
events = storage.get_recent_events(8)
if events:
    st.dataframe(
        pd.DataFrame(
            [
                {"Day": e["day"], "Activity": e["kind"], "Detail": e["detail"], "XP": e["xp"]}
                for e in events
            ]
        ),
        width="stretch",
        hide_index=True,
    )
else:
    st.caption("No activity yet — start a scenario to see your learning trace here.")

st.divider()
st.subheader("Certificate of completion")
st.caption("Printable, dependency-free PDF. Add your name in the sidebar first.")
cc1, cc2 = st.columns(2)
with cc1:
    pdf = build_certificate_pdf(name, cefr, xp, len(completed), len(SCENARIOS), streak)
    st.download_button(
        "⬇ Download certificate (PDF)",
        data=pdf,
        file_name=certificate_filename(name),
        mime="application/pdf",
        width="stretch",
    )
with cc2:
    html = build_certificate_html(name, cefr, xp, len(completed), len(SCENARIOS), streak)
    st.download_button(
        "⬇ Download printable HTML",
        data=html.encode("utf-8"),
        file_name=certificate_filename(name).replace(".pdf", ".html"),
        mime="text/html",
        width="stretch",
    )

st.divider()
with st.expander("Demo controls"):
    st.warning("This deletes all local profile data, cards, progress and XP. Useful before a fresh demo.")
    if st.checkbox("I understand this resets everything"):
        if st.button("Reset demo data", type="secondary"):
            storage.reset_all()
            for key in ["learner_name", "revealed_hints", "session_results", "review_index"]:
                st.session_state.pop(key, None)
            st.toast("Demo data reset")
            safe_rerun()
