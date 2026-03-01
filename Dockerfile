# .dockerignore
# *.pyc
# __pycache__
# .git
# .gitignore
# README.md
# *.log
# .env
# .venv
# venv/
# env/
# test/
# tests/

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('/tmp/test.log', 'test'); logger.info('test')"]