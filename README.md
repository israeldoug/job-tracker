# Job Tracker + RoleFit — one PythonAnywhere app (free)

Two apps, **one** free PythonAnywhere web app (the free plan allows only 1 web app per account):

- **Job Tracker** at `/` — REST API + SQLite + Route Map UI (unchanged).
- **RoleFit** at `/rolefit/` — Flask rebuild of the Streamlit RoleFit app. Same UI (same
  colors, fonts, buttons, cards, chips, spacing — `rolefit/atelier.css` is the live app's
  exact stylesheet) and the same TF-IDF scoring code (`rolefit/matcher.py`, copied unchanged).

Job Tracker itself: Python stdlib only. No dependencies, no accounts to run locally.
RoleFit needs the deps in `requirements.txt`.

## Run

```bash
python3 app.py            # Job Tracker only: http://127.0.0.1:5001 (stdlib, no deps)
python3 tests/test_api.py # TESTS PASS
pip install -r requirements.txt && python3 wsgi.py  # combined: Job Tracker /  +  RoleFit /rolefit/
```

RoleFit only: `cd rolefit && python3 flask_app.py` (port 5002).

## How it routes

`wsgi.py` at the app root is the single entry point PythonAnywhere loads:

- `/` and `/api/jobs`, `/api/stats`, static files → Job Tracker (`app.py` — one request core
  used by both the local server and the WSGI `application` callable; API and UI unchanged).
- `/rolefit/` → RoleFit Flask app (`rolefit/flask_app.py` + `rolefit/matcher.py`,
  `rolefit/sample_data.py`, `rolefit/ai_analysis.py`, `rolefit/atelier.css`).

## API (unchanged)

- `GET /api/jobs` — list
- `POST /api/jobs` — `{company*, role*, status, applied_on, link, notes, salary}`
- `GET /api/jobs/<id>`, `PATCH /api/jobs/<id>`, `DELETE /api/jobs/<id>`
- `GET /api/stats` — total + by status
- Statuses: `applied`, `screening`, `interview`, `offer`, `rejected`

## UI: Route Map (unchanged — static files byte-identical)

- Black transit header, 6 stations as filters, boarding-pass tickets with 4-stop progress, stub stamp.
- Advance runs `Applied → Screening → Interview` only.
- At **Interview**, the Next button becomes a fork: green **Offer** stamp and red **Rejected** stamp. Offer and Rejected are terminal ends — no Offer→Rejected chain.
- Ticket progress labels (Applied / Screening / Interview / Offer) are spaced with side padding so SCREENING and INTERVIEW never crowd.
- Add job, station filters, two-tap Delete, stats, toasts, header clock. No libraries, no web fonts.

## RoleFit (Flask rebuild, UI unchanged)

- Same three screens: home → input (paste text / upload PDF, live word counts) → results
  (score out of 100, band, skills found/missing chips, quick summary + Copy, optional AI).
- Same scoring: `matcher.compute_match` (TF-IDF + skill overlap) — copied unchanged.
- Same design: `atelier.css` is the original Streamlit app's exact stylesheet; the Flask
  templates reuse its classes and markup. Verified side-by-side against the live app.
- Optional AI: set the `GEMINI_API_KEY` env var (PythonAnywhere Web tab env) — offline scoring works without it.

## Live

- Job Tracker: https://israeldoug.pythonanywhere.com/
- RoleFit: https://israeldoug.pythonanywhere.com/rolefit/

## Screenshots

![Desktop](screenshots/desktop.png)

![Mobile](screenshots/mobile.png)

## Stack

Python 3 + SQLite + HTML/CSS/JS (Job Tracker, stdlib only) · Flask + PyMuPDF + scikit-learn + pypdf (RoleFit). Real CRUD, validation, stats.

## Deploy: PythonAnywhere (free, one account, both apps)

The app runs on PythonAnywhere's free tier — no credit card, and the
SQLite database (`jobs.db`) lives on persistent disk, so jobs are kept
between visits. `wsgi.py` is the WSGI entry point PythonAnywhere loads.

1. Create a free account at pythonanywhere.com (no card needed).
2. Upload the repo (or `git clone` it) into your project directory,
   e.g. `/home/<username>/job-tracker`.
3. Go to the Web tab → Add a new web app → Manual → Python 3.
4. Create a virtualenv and install RoleFit's deps:
   `mkvirtualenv --python=python3.10 venv && pip install -r ~/job-tracker/requirements.txt`
   (Job Tracker alone needs none.)
5. Open the WSGI configuration file and point it at the repo, e.g.:

   ```python
   import sys
   sys.path.insert(0, "/home/<username>/job-tracker")
   from wsgi import application
   ```

6. Set the project path to the repo folder, then hit **Reload**.
7. Open `https://israeldoug.pythonanywhere.com/` (Job Tracker) and
   `https://israeldoug.pythonanywhere.com/rolefit/` (RoleFit).

Note: the free web app must be renewed manually about once a month
(one tap on the Web tab). No secrets are committed here.

GitHub: israeldoug/job-tracker
