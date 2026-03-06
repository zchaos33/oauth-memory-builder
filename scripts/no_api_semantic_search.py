#!/usr/bin/env python3
"""
No-API semantic-ish memory search for OpenClaw workspaces.
- Indexes MEMORY.md + memory/*.md
- Chunks text
- Uses local hashed vectors + synonym expansion (no external API, no key)
- Returns top matching chunks with path/line ranges + score
"""

from __future__ import annotations
import argparse
import hashlib
import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

DIM = 512
WORD_RE = re.compile(r"[a-zA-Z0-9']+")

SYNONYMS = {
    "remember": ["memory", "recall", "remembered"],
    "decision": ["decisions", "choice", "chose"],
    "todo": ["task", "next", "action", "backlog"],
    "issue": ["bug", "problem", "failure", "error"],
    "progress": ["status", "update", "done", "active"],
    "books": ["book", "fba", "ebay", "listing"],
    "money": ["cost", "spend", "price", "billing"],
}

@dataclass
class Chunk:
    path: str
    start_line: int
    end_line: int
    text: str


def stable_bucket(token: str) -> int:
    h = hashlib.sha1(token.encode("utf-8")).hexdigest()
    return int(h[:8], 16) % DIM


def tokenize(text: str) -> List[str]:
    toks = [t.lower() for t in WORD_RE.findall(text)]
    out = []
    for t in toks:
        if len(t) <= 2:
            continue
        if t.endswith("ing") and len(t) > 5:
            t = t[:-3]
        elif t.endswith("ed") and len(t) > 4:
            t = t[:-2]
        elif t.endswith("s") and len(t) > 4:
            t = t[:-1]
        out.append(t)
    return out


def expand_query(tokens: List[str]) -> List[str]:
    expanded = list(tokens)
    for t in tokens:
        expanded.extend(SYNONYMS.get(t, []))
    return expanded


def to_vec(tokens: List[str]) -> List[float]:
    vec = [0.0] * DIM
    if not tokens:
        return vec
    tf = {}
    for t in tokens:
        tf[t] = tf.get(t, 0) + 1
    for tok, count in tf.items():
        idx = stable_bucket(tok)
        vec[idx] += 1.0 + math.log1p(count)
    # l2 normalize
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def read_chunks(path: Path, lines_per_chunk: int = 20, overlap: int = 5) -> List[Chunk]:
    lines = path.read_text(errors="ignore").splitlines()
    out: List[Chunk] = []
    i = 0
    step = max(1, lines_per_chunk - overlap)
    while i < len(lines):
        j = min(len(lines), i + lines_per_chunk)
        text = "\n".join(lines[i:j]).strip()
        if text:
            out.append(Chunk(str(path), i + 1, j, text))
        i += step
    return out


def discover_files(workspace: Path) -> List[Path]:
    files = []
    # High-signal core files first
    for name in ["MEMORY.md", "USER.md", "AGENTS.md", "SOUL.md", "HEARTBEAT.md"]:
        p = workspace / name
        if p.exists():
            files.append(p)

    # Daily memory logs, skip known noisy giant dumps
    mem_dir = workspace / "memory"
    if mem_dir.exists():
        for p in sorted(mem_dir.glob("*.md")):
            n = p.name.lower()
            if "team-channel" in n or "subagent-completion" in n:
                continue
            try:
                if p.stat().st_size > 120_000:
                    continue
            except OSError:
                pass
            files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--workspace", default=os.environ.get("OPENCLAW_WORKSPACE", str(Path(__file__).resolve().parents[3])))
    ap.add_argument("--top", type=int, default=8)
    args = ap.parse_args()

    ws = Path(args.workspace)
    files = discover_files(ws)
    if not files:
        print("No memory files found.")
        return 1

    chunks: List[Chunk] = []
    for f in files:
        chunks.extend(read_chunks(f))

    q_tokens = expand_query(tokenize(args.query))
    q_vec = to_vec(q_tokens)

    scored: List[Tuple[float, Chunk]] = []
    for ch in chunks:
        c_vec = to_vec(tokenize(ch.text))
        s = cosine(q_vec, c_vec)
        if s > 0:
            scored.append((s, ch))
    scored.sort(key=lambda x: x[0], reverse=True)

    print(f"Query: {args.query}")
    print(f"Files indexed: {len(files)} | Chunks indexed: {len(chunks)}")
    print("Top matches:")
    for rank, (score, ch) in enumerate(scored[: args.top], start=1):
        snippet = ch.text.replace("\n", " ")[:180]
        print(f"{rank}. score={score:.4f} | {ch.path}#{ch.start_line}-{ch.end_line}")
        print(f"   {snippet}")

    if not scored:
        print("No matches.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
