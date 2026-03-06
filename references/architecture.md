# Architecture

## Goal
Enable semantic memory for OpenClaw with OAuth-first strategy where possible.

## Modes
- Mode A (preferred): native OAuth-capable memory provider path.
- Mode B (fallback): localhost embedding proxy that bridges OAuth auth to embedding endpoint.

## Probe-first checkpoints
1. Provider availability (`openclaw memory status --deep`)
2. Embeddings readiness
3. Indexed files/chunks
4. Search quality (known phrase hit)

## Success criteria
- Memory provider healthy
- Index completes
- Semantic queries return expected context
- Rollback plan documented
