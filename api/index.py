"""
Vercel Serverless Function Entrypoint
Exposes the Flask WSGI `app` instance from the root `app.py` module.
"""

import os
import sys

# Ensure project root is on sys.path so `app` and `expert_engine` import cleanly
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import app  # noqa: E402, F401
