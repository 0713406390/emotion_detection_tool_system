"""
WSGI entry point for production deployment
Use this with Gunicorn, uWSGI, or other WSGI servers
"""

import os
import sys

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Set production environment if not already set
if 'FLASK_ENV' not in os.environ:
    os.environ['FLASK_ENV'] = 'production'

# Import the Flask app
from src.app import app as application

# For backwards compatibility
app = application

if __name__ == "__main__":
    # This is used when running locally only
    application.run()
