# custom-logger

A Python logging wrapper that filters binary data and includes repository URL context in log messages.

## Features

- Filters binary data (bytes) from log messages to prevent corruption
- Includes repository URL in all log entries for context
- Custom log format with timestamp, level, repository, and message
- Works with Python standard library logging module

## Installation

This is a library module. To use it:

**Option 1: Copy the module**
```bash
cp custom_logger.py /path/to/your/project/
```

**Option 2: Install as a package**
```bash
pip install -e .
```
(Requires setup.py or pyproject.toml to be created)

## Usage

### Basic Logger Setup

```python
# your_project.py
from custom_logger import get_logger

log_file = '/path/to/your/log/file.log'
repo_url = 'https://your.repo.url'

logger = get_logger(log_file, repo_url)

# Use the logger
logger.debug('This is a debug message')
logger.info('This is an info message')
logger.error('This is an error message')
```

### Using BinaryFilter Directly

```python
from custom_logger import BinaryFilter, get_logger

# BinaryFilter automatically skips:
# - Log records with bytes as the message
# - Log records containing "STREAM" in the message

logger = get_logger("app.log", "https://github.com/username/repo")

# These will be logged:
logger.info("Normal text message")

# These will be filtered out:
logger.info(b"binary data")  # Skipped (bytes)
logger.info("STREAM data")    # Skipped (contains "STREAM")
```

## Usage

```python
# your_project.py
from custom_logger import get_logger

log_file = '/path/to/your/log/file.log'
repo_url = 'https://your.repo.url'

logger = get_logger(log_file, repo_url)

# Use the logger
logger.debug('This is a debug message')
logger.info('This is an info message')
logger.error('This is an error message')
```

## Testing

No test suite currently exists in this repository. To add tests:

```bash
pip install pytest
python -m pytest tests/ -v
```

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## License

MIT License
