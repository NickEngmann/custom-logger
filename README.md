# custom-logger
Custom Logger

A Python logging wrapper library that filters binary data and injects repository URLs into log messages.

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/your-repo/custom-logger.git
cd custom-logger
```

2. No external dependencies required — uses Python standard library only

## Usage

Import the logger and configure it with your log file path and repository URL:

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
- **Repository URL Injection**: Includes repository URL in all log output
- **Multiple Handlers**: Supports both file and console logging
- **Configurable Levels**: Set different log levels for file and console output

## Testing

This project currently has no test files. To run tests (when available):

```bash
python -m pytest tests/ -v
```

Note: pytest is a development dependency and not required for runtime use.

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Follow PEP 8 style guidelines
- Include docstrings for all public functions and classes
- Write tests for new features

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions, please open an issue on the GitHub repository.
