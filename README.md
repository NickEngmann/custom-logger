# custom-logger

A Python logging wrapper library that filters binary data and includes repository URLs in log formats.

## Installation

No external dependencies required. The library uses only Python's standard library.

```bash
# Clone the repository
git clone https://github.com/NickEngmann/custom-logger.git
cd custom-logger

# Install pytest for testing (optional)
pip install pytest
```

## Usage

```python
# your_project.py
from custom_logger import get_logger, BinaryFilter
import logging

log_file = '/path/to/your/log/file.log'
repo_url = 'https://your.repo.url'

# Create logger with file and console handlers
logger = get_logger(log_file, repo_url)

# Use the logger with text messages
logger.debug('This is a debug message')
logger.info('This is an info message')
logger.error('This is an error message')

# BinaryFilter automatically filters binary data
# Example: binary data will be filtered out
binary_data = b'STREAM: some binary content'
logger.info(binary_data)  # This will be filtered

# Manual BinaryFilter usage (if needed)
filter = BinaryFilter()
filter.filter(record)  # Returns True if message should be logged, False if filtered
```

### Features

- **Binary Data Filtering**: Automatically detects and filters binary data in log messages
- **Repository URL Tracking**: Includes repository URL in log format for traceability
- **Multiple Log Handlers**: Configures both file and console handlers with separate filters
- **Standard Library Only**: No external dependencies required
- **Module-Only Package**: This is a library module, not a CLI application. Import and use via `from custom_logger import get_logger`

## Testing

This project currently does not include test files. To add tests:

```bash
# Install pytest
pip install pytest

# Create tests directory and add test files
mkdir -p tests

# Run tests
python -m pytest tests/ -v
```

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License

## Author

Nick Engmann

## Repository

https://github.com/NickEngmann/custom-logger
