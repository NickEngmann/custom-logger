# .dockerignore
# *
# !custom_logger.py
# !requirements.txt
# !Dockerfile
# !.dockerignore

FROM python:3.12-slim

WORKDIR /app

COPY custom_logger.py .

CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('/tmp/test.log', 'test'); logger.info('test')"]