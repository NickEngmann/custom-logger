# .dockerignore
# .git
# __pycache__
# *.pyc
# *.pyo
# .env
# .venv
# venv
# dist
# build
# *.log
# .dockerignore
# Dockerfile

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'http://example.com')"]