"""
Pytest configuration – adds the backend root to sys.path so
all `app.*` imports resolve without installation.
"""
import sys
import os

# Insert backend/ directory into path so tests can import app.*
sys.path.insert(0, os.path.dirname(__file__) + "/..")
