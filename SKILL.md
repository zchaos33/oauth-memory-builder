---
name: oauth-memory-builder
description: Build and validate OAuth-backed semantic memory for OpenClaw using a probe-first, safe-by-default workflow. Use when user asks to enable memory embeddings via OAuth (especially ChatGPT/Codex OAuth), create an open-source implementation plan, or generate proof artifacts for rollout.
---

# oauth-memory-builder

## Use when
- User wants semantic memory enabled without blindly adding secrets.
- User asks for ChatGPT/Codex OAuth memory path research.
- User wants a reusable/open-source memory implementation workflow.

## Default mode
Probe first, patch second, verify always.

## Core constraints
- Never print raw tokens/secrets.
- Never claim memory is fixed without `openclaw memory status --deep` proof.
- If OAuth path is unsupported, report clearly and provide fallback architecture.

## Workflow
1. **Baseline probe**
   - Run `openclaw memory status --deep`.
   - Capture provider, index count, embeddings availability, errors.
2. **Capability check**
   - Confirm current model/auth path (e.g., `openai-codex/*` OAuth).
   - Confirm whether memory embeddings support that auth path natively.
3. **Choose implementation mode**
   - Mode A (preferred): native provider integration.
   - Mode B (fallback): localhost proxy bridge.
   - Mode C (no-key fallback): local semantic search (`no_api_semantic_search.py`) for meaning-aware retrieval without external APIs.
4. **Implementation scaffold**
   - Generate docs/scripts for safe rollout.
5. **E2E validation**
   - `openclaw memory index --verbose`
   - `openclaw memory search "known phrase"`
   - Mode C demo: `scripts/run_no_api_semantic_demo.sh`
6. **Proof pack**
   - Save command output snippets, changed files, and rollback steps.

## Deliverables
- Implementation plan markdown
- Risk + rollback section
- Verification transcript (commands + output)
- Open-source-ready checklist

## Safety gate
Ask before any medium/high-risk change (runtime config, auth, external side effects).
