# custom-logger

A Python logging wrapper library that filters binary data and injects repository URLs into log formats.

## Features

- Filters binary data from log messages
- Injects repository URL into all log entries
- Supports both file and console handlers
- No external dependencies (uses Python standard library)

## Installation

This library has no external dependencies. Clone the repository and ensure Python 3.x is available:

```bash
# Copy the source file to your project
cp custom_logger.py /path/to/your/project/

# Or install in development mode
cd /path/to/custom-logger
pip install -e .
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

### Example Output

```
2024-01-15 10:30:45,123 - INFO - https://your.repo.url - This is an info message
```

## Testing

No test files are currently present in the repository. To add tests:

1. Create a `tests/` directory
2. Add test files following pytest conventions
3. Run tests with: `python -m pytest tests/ -v`

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

See LICENSE file for details.
