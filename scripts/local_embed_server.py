#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, re, hashlib, math

HOST = "127.0.0.1"
PORT = 8765
DIM = 512
WORD_RE = re.compile(r"[a-zA-Z0-9']+")

def bucket(token: str) -> int:
    return int(hashlib.sha1(token.encode()).hexdigest()[:8], 16) % DIM

def tokenize(text: str):
    toks = [t.lower() for t in WORD_RE.findall(text or "")]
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

def embed(text: str):
    vec = [0.0] * DIM
    tf = {}
    for t in tokenize(text):
        tf[t] = tf.get(t, 0) + 1
    for tok, c in tf.items():
        vec[bucket(tok)] += 1.0 + math.log1p(c)
    norm = math.sqrt(sum(v*v for v in vec)) or 1.0
    return [v / norm for v in vec]

class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/health", "/v1/health"):
            self._send(200, {"ok": True, "service": "local-embed-server", "dim": DIM})
            return
        self._send(404, {"error": "not_found"})

    def do_POST(self):
        if self.path.rstrip("/") not in ("/v1/embeddings", "/embeddings"):
            self._send(404, {"error": "not_found"})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(n)
            req = json.loads(body.decode() or "{}")
            inp = req.get("input", "")
            model = req.get("model", "local-hash-512")
            if isinstance(inp, str):
                arr = [inp]
            elif isinstance(inp, list):
                arr = [str(x) for x in inp]
            else:
                arr = [str(inp)]
            data = []
            for i, t in enumerate(arr):
                data.append({"object": "embedding", "index": i, "embedding": embed(t)})
            self._send(200, {
                "object": "list",
                "data": data,
                "model": model,
                "usage": {"prompt_tokens": sum(len(tokenize(t)) for t in arr), "total_tokens": sum(len(tokenize(t)) for t in arr)}
            })
        except Exception as e:
            self._send(400, {"error": str(e)})

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    HTTPServer((HOST, PORT), H).serve_forever()
