# custom-logger

A custom Python logging wrapper that filters binary data and includes repo URL in log format.

## Features

- Filters out binary data (bytes objects) from log messages
- Filters out messages containing 'STREAM' to prevent binary data to console
- Includes repo URL in log format for traceability
- Provides both file and console logging handlers
- Configurable log level (defaults to DEBUG)

## Installation

No additional dependencies required - uses Python standard library logging module.

```bash
pip install pytest  # for testing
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

Run the test suite with pytest:

```bash
python -m pytest tests/ -v
```

## Contributing

Contributions are welcome. Please fork the repository and submit a pull request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Author

NickEngmann

## Links

- [GitHub Repository](https://github.com/NickEngmann/custom-logger)
- [Test PR](https://github.com/NickEngmann/custom-logger/pull/68)