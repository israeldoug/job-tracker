#!/usr/bin/env python3
"""Job Tracker backend — stdlib only.

One reusable request core (handle_request) powers both runners:
- the local ThreadingHTTPServer (`python3 app.py`, PORT env or 5001)
- the WSGI `application` callable used by PythonAnywhere (see wsgi.py)

API contract and static UI are unchanged from the HTTP-server-only build.
"""
import json
import os
import sqlite3
from datetime import date
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "jobs.db")
STATIC = os.path.join(BASE, "static")
STATUSES = ["applied", "screening", "interview", "offer", "rejected"]
PORT = int(os.environ.get("PORT", "5001"))
CONTENT_TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'applied',
                applied_on TEXT,
                link TEXT,
                notes TEXT,
                salary TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)


def row_to_job(r):
    return dict(r)


def _json(obj, status=200):
    body = json.dumps(obj).encode()
    return status, [("Content-Type", "application/json"),
                    ("Content-Length", str(len(body)))], body


def _get_job(jid):
    with db() as c:
        return c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()


def _parse_body(body):
    try:
        return json.loads(body.decode()) if body else {}
    except Exception:
        return {}


def handle_request(method, path, query="", headers=None, body=b""):
    """Reusable request core.

    Returns (status, headers list, body bytes). Both the HTTP server
    handler and the WSGI application callable delegate here, so the API
    contract is identical in every runner.
    """
    method = method.upper()

    # --- API: list / create ---
    if path == "/api/jobs":
        if method == "GET":
            with db() as c:
                rows = c.execute("SELECT * FROM jobs ORDER BY updated_at DESC").fetchall()
            return _json([row_to_job(r) for r in rows])
        if method == "POST":
            d = _parse_body(body)
            company = (d.get("company") or "").strip()
            role = (d.get("role") or "").strip()
            if not company or not role:
                return _json({"error": "company and role are required"}, 400)
            status = (d.get("status") or "applied").strip().lower()
            if status not in STATUSES:
                return _json({"error": f"status must be one of {STATUSES}"}, 400)
            applied_on = (d.get("applied_on") or str(date.today())).strip()
            link = (d.get("link") or "").strip()
            notes = (d.get("notes") or "").strip()
            salary = (d.get("salary") or "").strip()
            with db() as c:
                cur = c.execute(
                    "INSERT INTO jobs (company, role, status, applied_on, link, notes, salary) VALUES (?,?,?,?,?,?,?)",
                    (company, role, status, applied_on, link, notes, salary),
                )
                jid = cur.lastrowid
            return _json(row_to_job(_get_job(jid)), 201)
        return _json({"error": "not found"}, 404)

    # --- API: stats ---
    if path == "/api/stats" and method == "GET":
        with db() as c:
            rows = c.execute("SELECT status, COUNT(*) n FROM jobs GROUP BY status").fetchall()
        stats = {s: 0 for s in STATUSES}
        for r in rows:
            stats[r["status"]] = r["n"]
        with db() as c:
            total = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        return _json({"total": total, "by_status": stats})

    # --- API: single job ---
    if path.startswith("/api/jobs/"):
        jid = path.split("/")[-1]
        if method == "GET":
            r = _get_job(jid)
            if not r:
                return _json({"error": "not found"}, 404)
            return _json(row_to_job(r))
        if method == "PATCH":
            d = _parse_body(body)
            r = _get_job(jid)
            if not r:
                return _json({"error": "not found"}, 404)
            job = row_to_job(r)
            for f in ["company", "role", "applied_on", "link", "notes", "salary"]:
                if f in d:
                    job[f] = str(d[f]).strip()
            if "status" in d:
                s = str(d["status"]).strip().lower()
                if s not in STATUSES:
                    return _json({"error": f"status must be one of {STATUSES}"}, 400)
                job["status"] = s
            if not job["company"] or not job["role"]:
                return _json({"error": "company and role are required"}, 400)
            with db() as c:
                c.execute(
                    "UPDATE jobs SET company=?, role=?, status=?, applied_on=?, link=?, notes=?, salary=?, updated_at=datetime('now') WHERE id=?",
                    (job["company"], job["role"], job["status"], job["applied_on"], job["link"], job["notes"], job["salary"], jid),
                )
            return _json(row_to_job(_get_job(jid)))
        if method == "DELETE":
            with db() as c:
                cur = c.execute("DELETE FROM jobs WHERE id=?", (jid,))
            if cur.rowcount == 0:
                return _json({"error": "not found"}, 404)
            return _json({"deleted": int(jid)})
        return _json({"error": "not found"}, 404)

    # --- Static files ---
    if method == "GET":
        if path == "/":
            path = "/index.html"
        fp = os.path.join(STATIC, path.lstrip("/"))
        if os.path.isfile(fp):
            ext = os.path.splitext(fp)[1]
            ctype = CONTENT_TYPES.get(ext, "text/plain")
            with open(fp, "rb") as fh:
                data = fh.read()
            return 200, [("Content-Type", ctype),
                         ("Content-Length", str(len(data)))], data

    return _json({"error": "not found"}, 404)


# --- Runner 1: local HTTP server (unchanged behaviour) ---
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _serve(self, method):
        from urllib.parse import urlparse
        parsed = urlparse(self.path)
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n) if n else b""
        status, headers, data = handle_request(method, parsed.path, parsed.query,
                                               dict(self.headers), body)
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._serve("GET")

    def do_POST(self):
        self._serve("POST")

    def do_PATCH(self):
        self._serve("PATCH")

    def do_DELETE(self):
        self._serve("DELETE")


# --- Runner 2: WSGI (PythonAnywhere) ---
def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO") or "/"
    query = environ.get("QUERY_STRING", "")
    try:
        n = int(environ.get("CONTENT_LENGTH") or 0)
    except (TypeError, ValueError):
        n = 0
    body = environ["wsgi.input"].read(n) if n else b""
    status, headers, data = handle_request(method, path, query, {}, body)
    start_response(f"{status} {HTTPStatus(status).phrase}", headers)
    return [data]


init_db()

if __name__ == "__main__":
    print(f"Job Tracker on http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
