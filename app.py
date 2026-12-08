#!/usr/bin/env python3
"""Job Tracker backend — stdlib only. Local build, no accounts/deploy."""
import json
import os
import sqlite3
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "jobs.db")
STATIC = os.path.join(BASE, "static")
STATUSES = ["applied", "screening", "interview", "offer", "rejected"]
PORT = int(os.environ.get("PORT", "5001"))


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


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(n).decode() if n else ""
        try:
            return json.loads(raw) if raw else {}
        except Exception:
            return {}

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/jobs":
            with db() as c:
                rows = c.execute("SELECT * FROM jobs ORDER BY updated_at DESC").fetchall()
            return self.json([row_to_job(r) for r in rows])
        if path == "/api/stats":
            with db() as c:
                rows = c.execute("SELECT status, COUNT(*) n FROM jobs GROUP BY status").fetchall()
            stats = {s: 0 for s in STATUSES}
            for r in rows:
                stats[r["status"]] = r["n"]
            with db() as c:
                total = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            return self.json({"total": total, "by_status": stats})
        if path.startswith("/api/jobs/"):
            jid = path.split("/")[-1]
            with db() as c:
                r = c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
            if not r:
                return self.json({"error": "not found"}, 404)
            return self.json(row_to_job(r))
        # static
        if path == "/":
            path = "/index.html"
        fp = os.path.join(STATIC, path.lstrip("/"))
        if os.path.isfile(fp):
            ext = os.path.splitext(fp)[1]
            ctype = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}.get(ext, "text/plain")
            data = open(fp, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return self.json({"error": "not found"}, 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/jobs":
            return self.json({"error": "not found"}, 404)
        d = self.body()
        company = (d.get("company") or "").strip()
        role = (d.get("role") or "").strip()
        if not company or not role:
            return self.json({"error": "company and role are required"}, 400)
        status = (d.get("status") or "applied").strip().lower()
        if status not in STATUSES:
            return self.json({"error": f"status must be one of {STATUSES}"}, 400)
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
        with db() as c:
            r = c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
        return self.json(row_to_job(r), 201)

    def do_PATCH(self):
        path = urlparse(self.path).path
        if not path.startswith("/api/jobs/"):
            return self.json({"error": "not found"}, 404)
        jid = path.split("/")[-1]
        d = self.body()
        with db() as c:
            r = c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
        if not r:
            return self.json({"error": "not found"}, 404)
        job = row_to_job(r)
        for f in ["company", "role", "applied_on", "link", "notes", "salary"]:
            if f in d:
                job[f] = str(d[f]).strip()
        if "status" in d:
            s = str(d["status"]).strip().lower()
            if s not in STATUSES:
                return self.json({"error": f"status must be one of {STATUSES}"}, 400)
            job["status"] = s
        if not job["company"] or not job["role"]:
            return self.json({"error": "company and role are required"}, 400)
        with db() as c:
            c.execute(
                "UPDATE jobs SET company=?, role=?, status=?, applied_on=?, link=?, notes=?, salary=?, updated_at=datetime('now') WHERE id=?",
                (job["company"], job["role"], job["status"], job["applied_on"], job["link"], job["notes"], job["salary"], jid),
            )
        with db() as c:
            r = c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
        return self.json(row_to_job(r))

    def do_DELETE(self):
        path = urlparse(self.path).path
        if not path.startswith("/api/jobs/"):
            return self.json({"error": "not found"}, 404)
        jid = path.split("/")[-1]
        with db() as c:
            cur = c.execute("DELETE FROM jobs WHERE id=?", (jid,))
        if cur.rowcount == 0:
            return self.json({"error": "not found"}, 404)
        return self.json({"deleted": int(jid)})


if __name__ == "__main__":
    init_db()
    print(f"Job Tracker on http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
