"""Offline web chat for the Phase 2 bot, using only Python's standard library:

    python phase2/server.py            then open http://localhost:8000

POST /api/chat   {"session_id": "...", "message": "..."}  ->  {"session_id": "...", "reply": "...", "ms": 1.2}
POST /api/reset  {"session_id": "..."}                    ->  {"session_id": "..."}
Sessions are kept in memory only; nothing is logged or sent anywhere.
"""
import json
import sys
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dialogue  # noqa: E402

PAGE = (HERE / 'web' / 'index.html').read_bytes()
SESSIONS = {}
MAX_CHARS = 1000


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, ctype='application/json'):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self._send(200, PAGE, 'text/html; charset=utf-8')
        else:
            self._send(404, {'error': 'Not found'})

    def do_POST(self):
        try:
            length = min(int(self.headers.get('Content-Length', 0)), 10_000)
            body = json.loads(self.rfile.read(length) or b'{}')
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {'error': 'Bad request'})
        sid = body.get('session_id') or ''
        if sid not in SESSIONS:
            sid = uuid.uuid4().hex
            SESSIONS[sid] = dialogue.Session()
        if self.path == '/api/reset':
            SESSIONS[sid] = dialogue.Session()
            return self._send(200, {'session_id': sid})
        if self.path != '/api/chat':
            return self._send(404, {'error': 'Not found'})
        message = str(body.get('message', '')).strip()[:MAX_CHARS]
        start = time.perf_counter()
        reply = dialogue.reply(SESSIONS[sid], message)
        self._send(200, {'session_id': sid, 'reply': reply, 'ms': round((time.perf_counter() - start) * 1000, 2)})

    def log_message(self, *args):     # keep the console quiet
        pass


def main(port=8000):
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'Neo (Phase 2, offline) at http://localhost:{port}  -  Ctrl+C to stop')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
