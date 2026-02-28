# .dockerignore
# *.pyc
# __pycache__
# .git
# .gitignore
# *.md
# .env
# .venv
# venv/
# env/
# *.log
# tests/
# .pytest_cache/
# .coverage
# htmlcov/
# .tox/
# .eggs/
# *.egg-info/
# dist/
# build/

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]