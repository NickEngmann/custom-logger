# .dockerignore
# *.pyc
# __pycache__
# *.log
# .git
# .env
# .venv
# venv/
# env/
# test/
# tests/
# .pytest_cache/
# .coverage
# htmlcov/
# *.egg-info
# dist/
# build/
# *.tar.gz

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY custom_logger.py .

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('/tmp/test.log', 'test'); logger.info('test')"]