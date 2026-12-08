import json, urllib.request

BASE = "http://127.0.0.1:5001"

def call(method, path, data=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return r.status, json.loads(r.read().decode())

def main():
    status, job = call("POST", "/api/jobs", {"company": "Acme", "role": "Frontend Dev", "status": "applied"})
    assert status == 201, status
    jid = job["id"]
    assert job["company"] == "Acme"
    status, jobs = call("GET", "/api/jobs")
    assert any(j["id"] == jid for j in jobs)
    status, stats = call("GET", "/api/stats")
    assert stats["total"] >= 1 and stats["by_status"]["applied"] >= 1
    status, updated = call("PATCH", f"/api/jobs/{jid}", {"status": "interview"})
    assert updated["status"] == "interview"
    # validation: missing company must 400
    try:
        call("POST", "/api/jobs", {"role": "x"})
        raise SystemExit("expected 400")
    except urllib.error.HTTPError as e:
        assert e.code == 400
    status, deleted = call("DELETE", f"/api/jobs/{jid}")
    assert deleted["deleted"] == jid
    print("TESTS PASS")

if __name__ == "__main__":
    main()
