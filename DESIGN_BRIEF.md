# Job Tracker — UI Revamp Brief for Claude (Part 1)

Backend MUST NOT change. UI only.

Backend API (Python stdlib HTTP server + SQLite, static in /static):
- GET /api/jobs — list all jobs
- POST /api/jobs — {company*, role*, status, applied_on, link, notes, salary}
- GET /api/jobs/<id>
- PATCH /api/jobs/<id> — update fields, status must be one of applied/screening/interview/offer/rejected
- DELETE /api/jobs/<id>
- GET /api/stats — {total, by_status: {applied, screening, interview, offer, rejected}}

Validation: company and role required -> 400 if missing. status must be in list.

Current UI: minimal index.html with Add job form + All jobs list. app.js does fetch('/api/jobs') and fetch('/api/stats'), POST/PATCH/DELETE.

User brief (Israel): novel UI with clean animations and effects, design that leaves a lasting impression, nothing too graphic intensive but really cool. Polished desktop + mobile. Keep all existing functionality: add job, list jobs, stats, next stage, delete, job link, salary, notes.

Rules:
- Do NOT change app.py backend logic or API paths.
- Keep same endpoints, same field names.
- Part-by-part: Part 1 = design proposal + new static/index.html + static/styles.css + static/app.js full code. No screenshots yet — screenshots come after.
- Provide complete files ready to drop into /static, test locally.

What to deliver Part 1:
- 1-page design direction with color palette, typography, layout idea
- Complete new index.html, styles.css, app.js
- Brief rationale for animations (subtle, GPU-light, CSS + vanilla JS, no heavy libs)

Leave Stock Room / JS Lessons / RoleFit untouched.

## Claude model rule — Israel, 2026-12-08
Every Claude interaction must use Haiku 5.5 with Effort Max (Model: Haiku 5.5, Effort: Max). Verify in the model selector with a screenshot before sending work. This applies to every Claude session going forward.
Israel's UI goal (remember): novel UI with clean animations and effects, a design that leaves a lasting impression, nothing too graphic intensive but really cool. Current direction: complete redesign from this version, backend unchanged.
