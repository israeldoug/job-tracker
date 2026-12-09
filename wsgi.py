"""Combined WSGI entry point — Job Tracker + RoleFit on ONE PythonAnywhere app.

Routing:
  /            Job Tracker (Route Map UI + /api/jobs + /api/stats) — app.py, unchanged
  /rolefit/    RoleFit (Flask rebuild of the Streamlit app, same UI) — rolefit/flask_app.py

PythonAnywhere: point the Web tab's WSGI configuration file at this module
(e.g. /var/www/<username>_pythonanywhere_com_wsgi.py should contain):

    import sys
    sys.path.insert(0, "/home/<username>/job-tracker")
    from wsgi import application

Local run (combined):  python3 wsgi.py   (port 5001)
Local run (Job Tracker only, stdlib):  python3 app.py
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "rolefit"))

from app import application as _job_tracker_application  # noqa: E402
from flask_app import application as _rolefit_application  # noqa: E402


def application(environ, start_response):
    path = environ.get("PATH_INFO") or "/"
    if path == "/rolefit" or path.startswith("/rolefit/"):
        env = dict(environ)
        env["SCRIPT_NAME"] = "/rolefit"
        env["PATH_INFO"] = path[len("/rolefit"):] or "/"
        return _rolefit_application(env, start_response)
    return _job_tracker_application(environ, start_response)


if __name__ == "__main__":
    from wsgiref.simple_server import WSGIRequestHandler, make_server

    class Quiet(WSGIRequestHandler):
        def log_message(self, *a):
            pass

    port = int(os.environ.get("PORT", "5001"))
    print(f"Combined app on http://127.0.0.1:{port}  (Job Tracker /  +  RoleFit /rolefit/)")
    make_server("127.0.0.1", port, application, handler_class=Quiet).serve_forever()
