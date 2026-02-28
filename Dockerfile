# .dockerignore
# *.pyc
# __pycache__
# *.log
# .git
# .env
# .venv
# venv/
# env/
# *.md
# Dockerfile
# docker-compose.yml
# .dockerignore

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]