# .dockerignore:
# __pycache__/
# *.pyc
# *.pyo
# .env
# .git
# .gitignore
# *.md
# docs/
# tests/
# .pytest_cache/
# venv/
# .venv/

FROM python:3.12-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8080

CMD ["python", "custom_logger.py"]