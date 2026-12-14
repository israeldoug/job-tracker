# Job Tracker + RoleFit

Two portfolio apps in one Python deployment: a REST API job tracker with a Route Map UI, and RoleFit, a CV-to-job match scorer.

**Live:** [Job Tracker](https://israeldoug.pythonanywhere.com/) · [RoleFit](https://israeldoug.pythonanywhere.com/rolefit/)

![Job Tracker on desktop](screenshots/desktop.png)

![Job Tracker on mobile](screenshots/mobile.png)

## Job Tracker

- Add jobs and move them through Applied → Screening → Interview
- At Interview, choose **Offer** (green stamp) or **Rejected** (red stamp) — both are terminal
- Station filters, boarding-pass tickets with progress, two-tap delete, stats and toasts
- Persistent storage in SQLite

## RoleFit

- Paste a CV and job post, or upload a PDF CV
- Offline score out of 100 from TF-IDF similarity plus skill overlap, with skills found and missing
- Sample data, a copyable summary, and optional Gemini AI review when a key is configured on the server
- Offline scoring works with no key

## Tech stack

- **Job Tracker:** Python standard library only, SQLite, HTML/CSS/JavaScript — no dependencies
- **RoleFit:** Flask, scikit-learn (TF-IDF), PyMuPDF and pypdf
- **Hosting:** PythonAnywhere free tier, one web app — `wsgi.py` routes `/` to Job Tracker and `/rolefit/` to RoleFit

## Run locally

```bash
# Job Tracker only (no dependencies)
python3 app.py            # http://127.0.0.1:5001

# Both apps together
pip install -r requirements.txt
python3 wsgi.py           # Job Tracker at / + RoleFit at /rolefit/ (port 5001)

# RoleFit only
cd rolefit && python3 flask_app.py   # port 5002
```

## API

- `GET /api/jobs` — list applications
- `POST /api/jobs` — add an application (`company` and `role` required; optional `status`, `applied_on`, `link`, `notes`, `salary`)
- `GET /api/jobs/<id>` · `PATCH /api/jobs/<id>` · `DELETE /api/jobs/<id>`
- `GET /api/stats` — total plus counts by status
- Statuses: `applied`, `screening`, `interview`, `offer`, `rejected`

## Tests

With Job Tracker running locally (`python3 app.py`), run the API tests in another terminal:

```bash
python3 tests/test_api.py   # prints TESTS PASS
```

## Project structure

- `app.py` — Job Tracker server, API and UI logic (Python standard library)
- `static/` — Job Tracker front end
- `rolefit/flask_app.py` — RoleFit Flask app, served at `/rolefit/`
- `rolefit/matcher.py` — skill extraction and TF-IDF scoring
- `wsgi.py` — single PythonAnywhere entry point routing `/` and `/rolefit/`
- `tests/test_api.py` — API tests

## Deployment

The app runs on PythonAnywhere's free tier as one Manual Python web app, with the SQLite database on persistent disk so jobs are kept between visits. Point the Web tab's WSGI file at this repo's `wsgi.py`, then reload. The free web app is renewed monthly with one tap in the Web tab. No secrets are committed — RoleFit's optional AI key (`GEMINI_API_KEY`) is set server-side only.

Built by Israel Emoefe.
