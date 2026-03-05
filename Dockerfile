# .dockerignore
# .git
# __pycache__
# *.pyc
# *.pyo
# .env
# .idea
# .vscode
# *.log
# dist
# build
# .pytest_cache
# .mypy_cache
# .dockerignore
# Dockerfile

FROM python:3.12-slim

WORKDIR /app

# Install dependencies if a requirements.txt exists, otherwise skip
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Set environment variables to optimize for low memory
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# No web ports exposed as this is a CLI library
# EXPOSE is omitted as there are no web ports

# Run the entry point command
CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'http://example.com'); logger.info('test')"]