#!/usr/bin/env bash
set -euo pipefail

WS="${OPENCLAW_WORKSPACE:-$(cd "$(dirname "$0")/../../.." && pwd)}"
PY="$WS/skills/oauth-memory-builder/scripts/no_api_semantic_search.py"

echo "[no-api-semantic] timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 "$PY" "what are user preferences and safety rules" --workspace "$WS" --top 6
