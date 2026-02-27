# .dockerignore
# *.pyc
# __pycache__
# *.log
# .git
# .gitignore
# README.md
# .env
# .venv
# venv/
# env/
# test/
# tests/

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]