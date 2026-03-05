# custom-logger

A Python logging wrapper library that filters binary data from log messages and injects repository URLs into log formats.

## Features

- Filters binary data from log messages to prevent corruption
- Repository URL is injected into all log entries for traceability
- Both file and console handlers are configured by default
- No external dependencies required (uses Python standard library only)

## Installation

This library requires no installation - it uses only Python standard library. Simply copy `custom_logger.py` to your project directory or install it as a package:

```bash
# Option 1: Copy the file directly
cp custom_logger.py /path/to/your/project/

# Option 2: Install as a package (recommended)
pip install -e .
```

## Usage

```python
from custom_logger import get_logger, BinaryFilter

# Create a logger with file and console handlers
logger = get_logger('app.log', 'https://github.com/example/repo')

# Log normal messages
logger.info('This is a log message')

# Binary data is automatically filtered out
logger.debug('Debug message with binary data', b'\x00\x01\x02')

# Messages containing 'STREAM' are also filtered
logger.info('STREAM data should not appear')
```

## API Reference

### `get_logger(log_file: str, repo_url: str) -> logging.Logger`

Creates and returns a configured logger instance.

**Parameters:**
- `log_file` (str): Path to the log file
- `repo_url` (str): Repository URL to inject into log messages

**Returns:** A configured `logging.Logger` instance with file and console handlers

### `BinaryFilter`

A logging filter class that excludes binary data from log messages.

**Methods:**
- `filter(record)`: Returns False if the message is binary data or contains "STREAM", True otherwise

## Notes

- Logger level is set to DEBUG for both handlers
- The repository URL is formatted into the log message using `.format()`
- Binary data is filtered at the handler level, not the logger level
