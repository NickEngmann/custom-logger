# custom-logger

A Python logging wrapper library that filters binary data and injects repository URLs into log formats.

## Installation

This library has no external dependencies — it uses only the Python standard library.

### Using the library

```python
from custom_logger import get_logger

# Create a logger with file and console handlers
logger = get_logger('app.log', 'https://github.com/your-repo')
logger.info('Application started')
```

### Testing

To run tests (if you add them):

```bash
pip install pytest
python -m pytest tests/ -v
```

Note: pytest is only needed for testing, not for using the library.

## Usage

### Basic Example

```python
from custom_logger import get_logger

# Initialize logger with log file path and repository URL
logger = get_logger('myapp.log', 'https://github.com/username/repo')

# Log messages
logger.info('Application started')
logger.debug('Debug information')
logger.error('An error occurred')

# Binary data is automatically filtered
logger.info(b'\x00\x01\x02')  # This will be filtered out
```

### Features

- **Binary Data Filtering**: Automatically filters out binary data from log messages
- **Repository URL Injection**: Includes repository URL in all log entries
- **Dual Handlers**: Writes to both file and console
- **Console Level Control**: Console handler logs DEBUG and ERROR levels only
- **File Handler**: Writes all filtered messages to specified log file

## Testing

This project currently has no test suite. To add tests:

1. Create a `tests/` directory
2. Add test files (e.g., `tests/test_custom_logger.py`)
3. Install pytest: `pip install pytest`
4. Run tests: `python -m pytest tests/ -v`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License

## Author

Nick Engmann

## Pipeline Context

See [MARISOL.md](MARISOL.md) for build/test/history information.
 runtime dependencies required — uses Python standard library only.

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

### Features

- **Binary Data Filtering**: Automatically filters out binary data from log messages
- **Repository URL Injection**: Includes repository URL in log format for traceability
- **Dual Handlers**: Configures both file and console handlers
- **Level Filtering**: Console handler logs DEBUG and ERROR levels

## Testing

No test suite exists in the repository. To add tests:

```bash
pip install pytest
python -m pytest tests/ -v
```

## Contributing

Contributions are welcome. Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License

## Author

Nick Engmann

## Pipeline Context

See [MARISOL.md](MARISOL.md) for build/test/history information.
