# .dockerignore
# *
# !custom_logger.py
# !requirements.txt
# !Dockerfile
# .git
# .gitignore
# __pycache__
# *.pyc
# *.pyo
# .env
# .venv
# venv/
# env/
# *.log
# *.tmp
# *.swp
# *.swo
# *~

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]