#!/usr/bin/env bash
set -euo pipefail

echo "[e2e] timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"

echo "[e2e] status before"
openclaw memory status --deep || true

echo "[e2e] indexing"
openclaw memory index --verbose || true

echo "[e2e] status after"
openclaw memory status --deep || true

echo "[e2e] semantic search smoke test"
openclaw memory search --query "stable rules" || true

echo "[e2e] done"
