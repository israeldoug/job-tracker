"""WSGI entry point for PythonAnywhere.

Point the web app's WSGI configuration file at this module
(e.g. /var/www/<username>_pythonanywhere_com_wsgi.py should contain):

    import sys
    sys.path.insert(0, "/home/<username>/job-tracker")
    from wsgi import application
"""
from app import application  # noqa: F401
