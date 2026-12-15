"""Private, opt-in, read-only V2 preview for GitHub Codespaces.

This app is NOT a public deployment. The GitHub Codespaces forwarded port must
stay PRIVATE; Groq authentication is configured with a Codespaces secret.
Responses remain subject to V2 deterministic provenance and grounding checks.
"""
from __future__ import annotations

import os
import time

import streamlit as st

from agent import groq_v2
from agent.langgraph_v2 import Conversation
from agent.product_conversation_v2 import ProductConversation
from agent.general_match_analyst import GeneralMatchAnalyst, local_ollama_ready
from agent.v2_session_quality import measure_turn, failed_turn, rate_turn, report, json_report

def split_answer_for_display(answer: str) -> tuple[str, str | None]:
    """Show the verified conclusion first; keep its source tables accessible."""
    marker = "### Verified football evidence"
    if not answer.startswith("### Answer\n") or marker not in answer:
        return answer, None
    before, after = answer.split(marker, 1)
    if not before.strip() or not after.strip():
        return answer, None
    return before.strip(), marker + after


st.set_page_config(page_title="Football Copilot V2 | Private Preview",
                   page_icon="⚽", layout="centered")
st.title("⚽ Football Copilot V2")
st.caption("Private V2 product preview · verified Premier League insights · natural-language follow-ups")
st.info(
    "AI-led broad historical match analysis is available when your private Groq "
    "account is configured. The AI chooses a constrained analysis plan; DuckDB "
    "computes every number from the loaded seasons. With no API key, the "
    "existing facts-first route still works. This is a private experiment."
)

# Do not connect unless the user has deliberately set the Codespaces secret.
# The existing GitHub Actions secret is a different secret store.
ready = groq_v2.groq_ready()
st.sidebar.header("Experimental runtime")
st.sidebar.caption("Build: integrated facts-first V2 · 18 Nov 2026")
st.sidebar.write("**Groq model:** " + os.getenv("FOOTBALL_GROQ_MODEL", groq_v2.DEFAULT_MODEL))
st.sidebar.write("**Groq setup:** " + ("Ready (user-attested)" if ready else "Not configured"))
local_ready = local_ollama_ready()
provider_options = (["Groq"] if ready else []) + (["Local Qwen"] if local_ready else [])
selected_provider = (
    st.sidebar.selectbox("General AI planner", provider_options)
    if provider_options else None
)
ai_provider = ("groq" if selected_provider == "Groq" else
               "ollama" if selected_provider == "Local Qwen" else None)
ai_enabled = st.sidebar.checkbox(
    "AI-led general football analyst",
    value=ai_provider is not None,
    disabled=ai_provider is None,
    help="Model interprets the question; Python executes every approved match calculation.",
)
if not ai_provider:
    st.sidebar.info(
        "General AI needs either private Groq credentials or a running local Ollama "
        "Qwen model. Facts-first V2 still works without either. "
        "See docs/AI_GENERAL_MATCH_ANALYST.md."
    )
st.sidebar.caption(
    "The Free plan and Zero Data Retention flags are user attestations, "
    "not a verified reading of your Groq account."
)
st.sidebar.warning(
    "Keep forwarded port 8501 PRIVATE. Do not put any API key in chat or GitHub files. "
    "No production or prediction assets are modified."
)

if st.sidebar.button("Clear conversation", use_container_width=True):
    st.session_state.pop("v2_private_conversation", None)
    st.session_state.pop("v2_general_match_analyst", None)
    st.session_state.pop("v2_private_messages", None)
    st.session_state.pop("v2_queued_question", None)
    st.rerun()

if not ready:
    st.sidebar.info("Groq is off. Verified recent-form questions still work without it.")

if "v2_private_conversation" not in st.session_state:
    legacy = (Conversation(planner=groq_v2.groq_planner,
                           synthesizer=groq_v2.groq_synthesizer)
              if ready else None)
    st.session_state.v2_private_conversation = ProductConversation(legacy=legacy)
if ("v2_general_match_analyst" not in st.session_state or
        st.session_state.v2_general_match_analyst.provider != ai_provider):
    st.session_state.v2_general_match_analyst = GeneralMatchAnalyst(provider=ai_provider or "groq")
if "v2_private_messages" not in st.session_state:
    st.session_state.v2_private_messages = []
if "v2_queued_question" not in st.session_state:
    st.session_state.v2_queued_question = None

# Explicit, local-only session quality review. No analytics service, no
# automatic upload: only a user-initiated download of metadata, no question
# content, team names, full answers, raw tool rows or access tokens.
observed = [item["quality"] for item in st.session_state.v2_private_messages
            if item.get("role") == "assistant" and isinstance(item.get("quality"), dict)]
quality_summary = report(observed)
st.sidebar.markdown("#### Session quality (this browser session)")
st.sidebar.caption("Measured here, not an independent source or user study.")
st.sidebar.write(
    f"Answered: {quality_summary['completed']}/{quality_summary['turns']} · "
    f"Safe errors: {quality_summary['safe_errors']} · "
    f"Remote requests: {quality_summary['remote_requests']}"
)
if quality_summary["p50_ms"] is not None:
    st.sidebar.write(
        f"Elapsed P50: {quality_summary['p50_ms'] / 1000:.2f}s · "
        f"P95: {quality_summary['p95_ms'] / 1000:.2f}s"
    )
    if quality_summary["synthesis_attempts_observed"]:
        st.sidebar.caption(
            "Observed synthesis accepted: "
            f"{quality_summary['synthesis_accepted_observed']}/"
            f"{quality_summary['synthesis_attempts_observed']} (trace-based only)"
        )
    st.sidebar.download_button(
        "Export anonymous session metrics",
        data=json_report(observed),
        file_name="football-v2-session-quality.json",
        mime="application/json",
        help="Metadata only. Does not include your questions, football answers or credentials.",
    )

st.markdown("##### Try a real question")
examples = [
    ("Recent form", "Compare Liverpool and Arsenal over their last 10 matches"),
    ("Five-match trend", "Has Arsenal's defence improved in its most recent five matches compared with the previous five?"),
    ("Opponent context", "Compare Arsenal and Liverpool's last seven matches and the strength of opponents they faced."),
    ("Why question", "Why did Brighton score more than Brentford over their last seven matches?"),
    ("H07 (optional Groq)", "Why was H07 rejected?"),
]
sample = None
for label, question in examples:
    if st.button(label, key="sample_" + label):
        sample = question

messages = st.session_state.v2_private_messages
latest_answer_index = next(
    (i for i in range(len(messages) - 1, -1, -1)
     if messages[i]["role"] == "assistant"), None
)
for idx, item in enumerate(messages):
    with st.chat_message(item["role"]):
        summary, details = (split_answer_for_display(item["content"])
                            if item["role"] == "assistant"
                            else (item["content"], None))
        st.markdown(summary)
        if details:
            with st.expander("Verified statistics and sources", expanded=False):
                st.markdown(details)
        if item["role"] == "assistant":
            st.caption(item["status"])
            if idx == latest_answer_index and item.get("followups"):
                st.caption("Ask a follow-up")
                columns = st.columns(len(item["followups"]))
                for i, suggestion in enumerate(item["followups"]):
                    if columns[i].button(suggestion, key=f"followup_{idx}_{i}",
                                         use_container_width=True):
                        st.session_state.v2_queued_question = suggestion
                        st.rerun()
            if idx == latest_answer_index and item.get("quality"):
                st.caption("Was this answer useful? (optional, only saved in this session)")
                a, b = st.columns(2)
                if a.button("Useful", key=f"quality_good_{idx}"):
                    rate_turn(item["quality"], "useful")
                    st.rerun()
                if b.button("Needs work", key=f"quality_bad_{idx}"):
                    rate_turn(item["quality"], "needs_work")
                    st.rerun()
            with st.expander("How this answer was produced", expanded=False):
                st.write("Read-only tools:", ", ".join(item["tools"]) if item["tools"] else "None")
                st.write("Execution trace:", ", ".join(item["trace"]))
                if item["sources"]:
                    st.write("Evidence sources:", "; ".join(item["sources"]))

typed = st.chat_input("Ask about completed results, form, GW8 or model evaluations")
question = typed or st.session_state.v2_queued_question or sample
st.session_state.v2_queued_question = None
if question:
    st.session_state.v2_private_messages.append({"role": "user", "content": question})
    with st.spinner("Checking verified football data..."):
        started = time.perf_counter()
        before = groq_v2._calls
        try:
            if ai_enabled and ai_provider:
                result = st.session_state.v2_general_match_analyst.ask(
                    question, thread_id="private-preview")
                if not result["complete"]:
                    fallback = st.session_state.v2_private_conversation.ask(
                        question, thread_id="private-preview")
                    if fallback.get("complete"):
                        result = {**fallback, "trace": ["ai_general_plan_unavailable"] + fallback.get("trace", [])}
            else:
                result = st.session_state.v2_private_conversation.ask(
                    question, thread_id="private-preview"
                )
            evidence = result.get("evidence", [])
            trace = result.get("trace", [])
            calls = groq_v2._calls - before
            outcome = (
                "AI planned, Python verified" if
                result.get("route") == "ai_general_match_analysis" else
                "Verified Python investigation" if
                result.get("route") == "deterministic_investigation" else
                "Evidence audit rejected incomplete answer" if
                result.get("route") == "verified_data_rejected" else
                "Legacy V2 route (optional Groq)" if
                result.get("route") == "legacy_v2" else
                "Outside supported offline queries"
            )
            sources = list(dict.fromkeys(
                e["result"]["source"]
                for e in evidence
                if isinstance(e.get("result"), dict) and e["result"].get("source")
            ))
            elapsed_ms = (time.perf_counter() - started) * 1000
            item = {
                "quality": measure_turn(result, elapsed_ms, calls),
                "role": "assistant",
                "content": result["answer"],
                "tools": [e["tool"] for e in evidence],
                "sources": sources,
                "trace": trace,
                "followups": result.get("followups", []) if result.get("complete") else [],
                "status": f"{outcome} · {calls} Groq request(s) this turn",
            }
        except Exception:
            # Never render potentially sensitive exception messages.
            item = {
                "quality": failed_turn((time.perf_counter() - started) * 1000,
                                       max(0, groq_v2._calls - before)),
                "role": "assistant",
                "content": "The experimental request could not be completed. No football data was changed.",
                "tools": [], "sources": [], "trace": [],
                "status": "Safe error; request details not shown",
            }
        st.session_state.v2_private_messages.append(item)
    st.rerun()
