#!/usr/bin/env bash
set -euo pipefail

echo "[probe] timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "[probe] openclaw memory status --deep"
openclaw memory status --deep || true

echo "[probe] openclaw status (memory section)"
openclaw status | sed -n '1,80p' || true

echo "[probe] complete"
