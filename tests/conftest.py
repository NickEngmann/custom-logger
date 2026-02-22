# tests/conftest.py
import sys
import os

# Ensure the parent directory is in sys.path so we can import custom_logger
test_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(test_dir)
sys.path.insert(0, project_root)