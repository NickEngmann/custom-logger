# .dockerignore
# *
# !custom_logger.py
# !requirements.txt
# .git
# .gitignore
# __pycache__
# *.pyc
# *.pyo
# *.pyd
# .pytest_cache
# .tox
# .coverage
# htmlcov/
# *.egg-info
# dist/
# build/
# *.log
# .env
# .venv
# venv/
# env/
# *.md
# README*
# LICENSE*
# .dockerignore
# Dockerfile
# docker-compose*.yml
# .idea/
# .vscode/
# *.swp
# *.swo
# *~

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]