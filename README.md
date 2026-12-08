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

## Deploy note

The app is SQLite-backed and runs anywhere Python does. A free public URL needs a host account (e.g. Render) + a managed Postgres swap, or any Python host with persistent disk. If deploying, change `app.py` DB layer from SQLite to Postgres and set `PORT` from the host; the API and static stay the same. No secrets are committed here.

GitHub: israeldoug/job-tracker
