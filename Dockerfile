# .dockerignore
# *.pyc
# __pycache__
# *.log
# .git
# .env
# .gitignore
# README.md
# tests/
# .pytest/
# .coverage
# htmlcov/
# .mypy_cache/
# .ruff_cache/

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY custom_logger.py .

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('/tmp/test.log', 'test'); logger.info('test')"]