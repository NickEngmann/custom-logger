# MARISOL.md — Pipeline Context

## Project Overview
custom-logger is a Python logging wrapper library that filters binary data from log messages and includes a repository URL in the log format. It provides a BinaryFilter class to skip logging binary data (bytes or "STREAM" messages) and a get_logger function to create configured loggers with file and console handlers.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library logging module)
- **Docker image**: python:3.12-slim
- **Install deps**: pip install pytest (only test framework needed; library uses standard library)
- **Run**: no runnable entry point (library/module only, import and use in your code)

## Testing
- **Test framework**: pytest (if tests are added)
- **Test command**: python -m pytest tests/ -v (requires tests directory to exist)
- **Hardware mocks needed**: no
- **Known test issues**: No tests directory exists in this repository; tests would need to be created

## Pipeline History
- Initial pipeline run: Project structure analyzed, no CI/CD configuration found
- No automated test runs executed (no tests directory exists)

## Known Issues
- No tests directory exists in the repository
- No requirements.txt or setup.py for package installation
- No CI/CD configuration files found

## Notes
- Main module: custom_logger.py
- BinaryFilter class filters out binary data (bytes) and "STREAM" messages from log records
- get_logger function creates a logger with file and console handlers, both using BinaryFilter
- Repository URL is included in log format via get_logger parameter
- Uses Python standard library logging module only
- No external dependencies required
