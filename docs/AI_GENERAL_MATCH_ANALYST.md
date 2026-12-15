# Football Copilot — general AI match analyst (architecture correction, December 2026)

The original objective is an **AI analyst**, not a keyword-matching scripted chatbot.
[PR #49](https://github.com/dhandan/football-copilot/pull/49) adds a new,
genuinely model-planned historical analysis path to the **main Streamlit app** and
private preview. It is experimental until the actual LLM produces reliable plans
on genuinely unseen questions; don't claim that deterministic-unit tests prove
model comprehension.

## How it works

1. A local **Qwen/Ollama** model or explicitly enabled private **Groq** model
   reads your natural-language question plus the *actual available*
   seasons, teams, metrics and allowed analytic operations.
2. The LLM returns a **compact typed JSON analysis plan**, never executable Python/SQL
   or a football result. It chooses the analytical operation (aggregation,
   ranking, match list, longest run or cross-season change), metric and ordering.
   **Python independently extracts explicit teams, seasons, opponents, venues
   and dates from the user's words and verified previous conversation context.**
   The model does not get to invent those source filters.
3. Pydantic rejects unknown fields, commands, bad teams/seasons, attempts
   to read files or request unsupported data. A separate semantic-alignment
   guard rejects plans that use the wrong requested metric, invented filters
   or misleading ranking directions. A fixed Python compiler then executes
   parameterised SELECT-only queries on the existing read-only DuckDB file.
4. The response is built from **verified returned rows**, with explicit season,
   source, filters and per-team-match sample. Multi-turn threads pass the
   previous validated plan to the LLM for follow-up interpretation.
5. The existing form investigator, historical validated tools, predictions,
   app rollback, and saved match results remain unchanged.

This is not unrestricted arbitrary SQL, an agent with filesystem/network
permissions or permission to modify prediction data. A cautious bounded
analysis language is sufficient to compose many **new questions without
coding one answer per phrase**.

## Run in your existing Codespace browser

Open **GitHub Codespaces → football-copilot**, then in its terminal:

```bash
git switch main
git pull --ff-only origin main
```

**Simplest local setup (after installing Ollama once):**

```bash
bash scripts/launch_general_ai.sh
```

This checks for a running localhost Ollama service, starts it if needed, pulls
the configured free model if it is missing, then runs the normal browser
application on Codespaces port 8501. It **does not install system software,
request credentials, register any paid service or open a public port**. The
model pull uses Codespaces storage/bandwidth. Switch on **AI general match
analyst (experimental)** in the sidebar; it remains OFF by default until
genuine model quality has passed independent release acceptance.

Two valid *alternative* AI providers, neither requiring paid inference:

**Local Qwen** (no cloud API key):
- Ollama server must be installed and running on localhost port 11434.
  If `ollama --version` fails, follow the official Ollama Linux installation
  instructions. Do not paste third-party installer scripts or install models
  from untrusted sources.
- Run `ollama pull qwen3:4b` **once**. If your Codespace is small, you can
  instead `ollama pull qwen3:0.6b` and set
  `export FOOTBALL_AGENT_MODEL=qwen3:0.6b`, accepting poorer planning quality.
- Start `ollama serve` in its own terminal (if Ollama has not already started).
  Check `ollama list`: the selected model must be present.

**Private Groq**, only where consent and Free/ZDR settings are verified:
- Keep `GROQ_API_KEY` in **Codespaces secrets**, not GitHub code or chat.
- Explicitly set `FOOTBALL_GROQ_ENABLED=1`,
  `FOOTBALL_GROQ_FREE_PLAN_CONFIRMED=1` and
  `FOOTBALL_GROQ_ZDR_CONFIRMED=1` only if actually true for your account.
- Never enter your secret in the Streamlit UI. Without authorisation the
  Groq planner stays unavailable; source-backed facts-first still works.

Then run:

```bash
python -m streamlit run app/streamlit_app.py \
  --server.address 0.0.0.0 --server.port 8501
```

In **PORTS** choose 8501 **Open in Browser**, with forwarding **PRIVATE**.
Sidebar: **AI general match analyst (experimental)** should be on when a
model is available; if disabled, no local model or authorised Groq was detected.
For the private diagnostic preview use
`python -m streamlit run app/v2_groq_preview.py --server.port 8501`
after stopping the original Streamlit process.

## Questions the new analysis language can handle

These are not case-specific intent rules; the same typed operations are
recomposed based on the LLM plan:

- Which club had the longest unbeaten streak in **2023/24**?
- Which club improved most on **points** between **2023/24 and 2024/25**?
- Which team kept the most **clean sheets** in **2024/25**?
- Show Arsenal's biggest **away defeats** in **2023/24**.
- How many goals did Liverpool score against Arsenal in 2023/24?
- What about Chelsea? (retains prior plan where the LLM correctly interprets it.)

The historical DuckDB presently contains **2021/22–2025/26**.
Official 2026/27 FPL snapshots are a separate, governed source and are
**not silently combined** with these historical analyses.

**Limitations:** The team-match table does not contain player-level records,
minute-by-minute goal events, half-time comebacks, xG, substitutions or
injuries. Unsupported requests must be clearly refused, not approximated.
An LLM may still choose a bad plan; typed validity is not proof the plan
matches the question. An actual model-originated unseen-question assessment
and human review are needed before default production promotion.

## Release criteria

- CI verifies historical database computations, multi-dimensional comparisons,
  SQL-injection rejection, unknown/unloaded data, multi-turn plan passing,
  preview/main UI syntax, existing V2 and original 40-question acceptance.
- **Separate live inference acceptance remains required**: run new user-origin
  questions with a genuine local Qwen or private authorised Groq model, compare
  the planned operation and final values against independent source answers,
  inspect factual correctness, UX and failure/timeout/latency. Record real
  evidence rather than calling developer-supplied plans independent LLM success.
- Keep existing facts-first default as fallback with rollback until AI
  comprehension has actual acceptance evidence.

## Real LLM verification boundary

The early live tests with Qwen3:0.6B and 4B were **NO-GO** (0/4 initially, then 1/4 correct after typed-output and source-filter safeguards). Those failures motivated the compact planner and separate source grounding. The compact planner must be evaluated anew with actual inference; until it passes, the main app's experimental general AI toggle stays **off by default**. The hard evidence is in `.github/workflows/ai-live-qwen-shadow.yml`, not the developer-mocked planner tests. User-run Groq is also not yet independently assessed. Never describe a valid plan schema or successful SQL execution as proof that the model understood arbitrary user questions.
