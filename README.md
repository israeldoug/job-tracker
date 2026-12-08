# Job Tracker — REST API + DB + Route Map UI

Python stdlib only. No dependencies, no accounts to run locally.

## Run

```
python3 app.py            # http://127.0.0.1:5001
python3 tests/test_api.py # TESTS PASS
```

## API (unchanged)

- `GET /api/jobs` — list
- `POST /api/jobs` — `{company*, role*, status, applied_on, link, notes, salary}`
- `GET /api/jobs/<id>`, `PATCH /api/jobs/<id>`, `DELETE /api/jobs/<id>`
- `GET /api/stats` — total + by status
- Statuses: `applied`, `screening`, `interview`, `offer`, `rejected`

## UI: Route Map (light transit signage)

- 6 stations as filters, boarding-pass tickets with 4-stop progress, stub stamp.
- Advance runs `Applied → Screening → Interview` only.
- At **Interview**, the Next button becomes a fork: green **Offer** stamp and red **Rejected** stamp. Offer and Rejected are terminal ends — no Offer→Rejected chain.
- Ticket progress labels (Applied / Screening / Interview / Offer) are spaced with side padding so SCREENING and INTERVIEW never crowd.
- Add job, station filters, two-tap Delete, stats, toasts, header clock. No libraries, no web fonts.

## Screenshots

![Desktop](screenshots/desktop.png)

![Mobile](screenshots/mobile.png)

## Stack

Python 3 stdlib HTTP server + SQLite + HTML/CSS/JS. Real CRUD, validation, stats.

## Deploy: PythonAnywhere (free)

The app runs on PythonAnywhere's free tier — no credit card, and the
SQLite database (`jobs.db`) lives on persistent disk, so jobs are kept
between visits. `app.py` exposes one request core used by both the local
server and the WSGI `application` callable; `wsgi.py` is the WSGI entry
point PythonAnywhere loads.

1. Create a free account at pythonanywhere.com (no card needed).
2. Upload the repo (or `git clone` it) into your project directory,
   e.g. `/home/<username>/job-tracker`.
3. Go to the Web tab → Add a new web app → Manual → Python 3.
4. Open the WSGI configuration file and point it at the repo, e.g.:

   ```python
   import sys
   sys.path.insert(0, "/home/<username>/job-tracker")
   from wsgi import application
   ```

5. Set the project path to the repo folder, then hit **Reload**.
6. Open `https://<username>.pythonanywhere.com/` — the live tracker.

Note: the free web app must be renewed manually about once a month
(one tap on the Web tab). No secrets are committed here.

GitHub: israeldoug/job-tracker
