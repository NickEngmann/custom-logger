# .dockerignore
# *
# !custom_logger.py
# !requirements.txt
# !Dockerfile
# !.dockerignore

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "custom_logger.py"]