# .dockerignore:
# __pycache__
# *.pyc
# *.pyo
# .env
# .git
# *.log
# venv/
# .venv/
# .idea
# .vscode
# *.swp
# .DS_Store
# sandbox-ssd.rules

FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'https://example.com'); logger.info('test')"]