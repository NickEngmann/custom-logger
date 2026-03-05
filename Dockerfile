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
# logs/

FROM python:3.12-slim

WORKDIR /app

# Install dependencies if a requirements.txt exists, otherwise skip
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Set environment variables to optimize for low memory
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Expose port if the project runs a web server (none in this summary, but included as per requirement)
# EXPOSE 8000

# Run the entry point
CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'http://example.com')"]