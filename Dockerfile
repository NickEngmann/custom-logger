# .dockerignore
# .git
# __pycache__
# *.pyc
# *.pyo
# .env
# .dockerignore
# Dockerfile
# README.md
# test.log

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'https://github.com/NickEngmann/custom-logger'); logger.info('Test')"]