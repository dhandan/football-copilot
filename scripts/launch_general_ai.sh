#!/usr/bin/env bash
# One-command Codespaces launch of the experimental local AI analyst.
# No paid APIs, no secret handling, no arbitrary external installer execution.
set -euo pipefail
cd "$(dirname "$0")/.."

MODEL="${FOOTBALL_AGENT_MODEL:-qwen3:4b}"
if ! command -v ollama >/dev/null 2>&1; then
  printf 'Local Ollama is not installed.\n'
  printf 'Follow the OFFICIAL Ollama installation instructions at https://ollama.com/download/linux\n'
  printf 'Then run this script again. Do not paste an API key into the terminal or repo.\n'
  exit 2
fi

if ! curl --silent --fail --max-time 2 http://127.0.0.1:11434/api/tags >/dev/null; then
  printf 'Starting Ollama privately on localhost...\n'
  nohup ollama serve >/tmp/football-copilot-ollama.log 2>&1 &
  for i in $(seq 1 25); do
    if curl --silent --fail --max-time 2 http://127.0.0.1:11434/api/tags >/dev/null; then
      break
    fi
    sleep 1
  done
fi

if ! curl --silent --fail --max-time 2 http://127.0.0.1:11434/api/tags >/dev/null; then
  printf 'Ollama did not start. Inspect /tmp/football-copilot-ollama.log.\n'
  exit 1
fi

if ! ollama list | awk 'NR>1 {print $1}' | grep -Fxq "$MODEL"; then
  printf 'One-time local model pull: %s. This uses Codespaces storage and bandwidth.\n' "$MODEL"
  ollama pull "$MODEL"
fi

printf 'Qwen available locally. Opening the Football Copilot browser server.\n'
printf 'In Codespaces PORTS, choose 8501 -> Open in Browser (PRIVATE).\n'
printf 'Enable the sidebar toggle: AI general match analyst (experimental).\n'
export FOOTBALL_AGENT_MODEL="$MODEL"
exec python -m streamlit run app/streamlit_app.py --server.address 0.0.0.0 --server.port 8501
