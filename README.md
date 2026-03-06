# oauth-memory-builder

No-key semantic memory workflow for OpenClaw (local embedding server + proof-first ops).

## Why
If you already pay for chat access, this avoids adding a separate embedding API bill while still enabling semantic memory behavior.

## What it includes
- `SKILL.md` — operating workflow
- `scripts/local_embed_server.py` — local OpenAI-compatible embeddings endpoint
- `scripts/no_api_semantic_search.py` — standalone local semantic-ish search utility
- `scripts/probe_oauth_embeddings.sh` — baseline diagnostics
- `scripts/run_memory_e2e.sh` — index/search validation
- `scripts/run_no_api_semantic_demo.sh` — quick demo
- `references/*` — architecture + release notes/checklist

## Quickstart
```bash
# 1) start local embed server
python3 skills/oauth-memory-builder/scripts/local_embed_server.py

# 2) configure OpenClaw memory to use local server
# (already applied in this workspace; adjust for yours)

# 3) validate
openclaw memory status --deep
openclaw memory index --verbose
openclaw memory search --query "your known phrase"
```

## Expected healthy state
- Provider: `openai`
- Model: `local-hash-512`
- Embeddings: `ready`
- Indexed files/chunks: non-zero

## Limitations
- Local hash embeddings are lightweight and not equal to SOTA semantic embeddings.
- Best for practical recall, not benchmark perfection.

## Security
- Runs on localhost (`127.0.0.1`) only.
- No external API keys required for the local embedding path.

## License
MIT
