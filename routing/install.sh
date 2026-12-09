#!/usr/bin/env bash
# Install the local-model routing job into Hermes (run on the Hermes host).
#
# What it does:
#   1. registers the local Ollama endpoint under `providers.ollama` in ~/.hermes/config.yaml
#      (additive: model.provider / model.default stay on the cloud model)
#   2. copies the cron script to ~/.hermes/scripts/ (Hermes only runs scripts from there)
#   3. creates a script-only Hermes cron job that summarises new announcements with the local
#      model every 2 hours and delivers the result to the chosen channel
#
# Usage: bash routing/install.sh [deliver-target]     (default: local, i.e. saved to a file;
#        use "telegram" to get the summaries in your Telegram home channel)
set -euo pipefail
DELIVER="${1:-local}"
HERE="$(cd "$(dirname "$0")" && pwd)"

hermes config set providers.ollama.base_url http://127.0.0.1:11434/v1
hermes config set providers.ollama.model qwen2.5:1.5b

mkdir -p ~/.hermes/scripts ~/.hermes/lab/announcements
cp "$HERE/summarize_announcements.py" ~/.hermes/scripts/summarize_announcements.py

hermes cron create "every 2h" \
  --name announcement-digest-local \
  --script summarize_announcements.py --no-agent \
  --deliver "$DELIVER"

echo "Done. Drop announcement .txt files into ~/.hermes/lab/announcements/ and run:"
echo "  hermes cron run <job id>      (ids: hermes cron list)"
