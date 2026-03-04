# .dockerignore
# .git
# .gitignore
# __pycache__
# *.pyc
# *.pyo
# .env
# .venv
# venv
# dist
# build
# *.log
# .dockerignore
# Dockerfile

FROM python:3.12-slim

WORKDIR /app

# Install dependencies if a requirements.txt exists
# Since the prompt mentions "Dependencies file ()" but is empty, we assume no external pip packages are needed
# or they are handled by the source code itself.
# If a requirements.txt is provided later, uncomment the line below:
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Set environment variables to optimize for low memory
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Expose ports if applicable (none for this CLI tool)
# EXPOSE 8000

# Run the entry point
CMD ["python", "-c", "from custom_logger import get_logger; logger = get_logger('test.log', 'https://example.com')"]