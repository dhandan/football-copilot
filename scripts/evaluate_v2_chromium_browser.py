"""Real Chromium/Streamlit browser assessment for the private facts-first V2.

Runs against a locally served Streamlit process in GitHub Actions.
This is real browser DOM interaction, NOT a deployed Codespaces session,
authenticated Groq test, independent human rating, or production SLA.
No browser prompts, raw answers or credentials are exported.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = os.getenv("V2_BROWSER_URL", "http://127.0.0.1:8501")
OUT = Path("reports/v2_acceptance/v2_chromium_browser_assessment.json")


def wait_messages(page, n):
    page.wait_for_function(
        "(n) => document.querySelectorAll('[data-testid="stChatMessage"]').length >= n",
        arg=n, timeout=65000,
    )


def run():
    measured = []
    checks = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        try:
            page.goto(URL, wait_until="domcontentloaded", timeout=60000)
            page.get_by_role("heading", name="Football Copilot V2").wait_for(timeout=60000)
            checks["real_chromium_render"] = True
            # These are deliberately published static regression prompts,
            # not unseen user-originated questions.
            started = time.perf_counter()
            page.get_by_role("button", name="Recent form", exact=True).click()
            wait_messages(page, 2)
            first = page.locator('[data-testid="stChatMessage"]').all_inner_texts()
            checks["first_grounded_answer"] = (
                len(first) >= 2
                and "Liverpool" in first[-1]
                and "Arsenal" in first[-1]
                and "Verified Python investigation" in first[-1]
                and "0 Groq request" in first[-1]
            )
            measured.append(round((time.perf_counter() - started) * 1000, 2))
            assert checks["first_grounded_answer"], "First browser answer missing factual or source route evidence"
            evidence = page.get_by_text("Verified statistics and sources", exact=True)
            evidence.first.click()
            page.get_by_text("### Verified football evidence").count()  # markdown may render as heading
            checks["source_panel_expands"] = bool(
                page.get_by_text("Verified football evidence", exact=False).count()
            )
            assert checks["source_panel_expands"], "Evidence disclosure missing"
            started = time.perf_counter()
            chat_input = page.locator('[data-testid="stChatInput"] textarea')
            chat_input.wait_for(timeout=20000)
            chat_input.fill("What about Chelsea?")
            chat_input.press("Enter")
            wait_messages(page, 4)
            second = page.locator('[data-testid="stChatMessage"]').all_inner_texts()
            checks["multi_turn_followup"] = (
                len(second) >= 4
                and "Chelsea" in second[-1]
                and "Verified Python investigation" in second[-1]
                and "0 Groq request" in second[-1]
            )
            measured.append(round((time.perf_counter() - started) * 1000, 2))
            assert checks["multi_turn_followup"], "Follow-up lost context or source reliability"
            # Only one answer's follow-up actions should be interactive.
            checks["followup_actions_present"] = page.get_by_text("Ask a follow-up", exact=True).count() == 1
            assert checks["followup_actions_present"], "Follow-up actions missing"
            # Explicit reset must clear prior context and visible session metrics.
            page.get_by_role("button", name="Clear conversation", exact=True).click()
            page.wait_for_function(
                "() => document.querySelectorAll('[data-testid="stChatMessage"]').length === 0",
                timeout=20000,
            )
            checks["reset_clears_chat"] = True
        finally:
            browser.close()
    result = {
        "scope": "ephemeral Linux GitHub Actions Chromium talking to localhost Streamlit V2 private preview",
        "question_origin": "developer-authored fixed regression prompts; not actual users",
        "live_groq_or_qwen_inference": False,
        "remote_codespaces_browser": False,
        "independent_human_rating": False,
        "browser": "chromium headless",
        "checks": checks,
        "passed": sum(bool(x) for x in checks.values()),
        "total": len(checks),
        "browser_turn_ms": measured,
        "hosted_latency_sla_proven": False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not all(checks.values()):
        raise AssertionError("Browser readiness checks incomplete")


if __name__ == "__main__":
    run()
