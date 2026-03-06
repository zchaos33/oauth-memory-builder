# Contributing

## Principles
- Probe first, patch second, verify always.
- No secret/token logging.
- Every behavior claim must have proof output.

## Local dev flow
1. Run `scripts/probe_oauth_embeddings.sh`
2. Run `scripts/run_memory_e2e.sh`
3. Run `scripts/run_no_api_semantic_demo.sh`
4. Attach outputs in PR description

## PR checklist
- [ ] Includes before/after status proof
- [ ] Includes rollback steps
- [ ] Keeps localhost-only defaults for local server
- [ ] Updates README if behavior changed
