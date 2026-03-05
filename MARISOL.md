# MARISOL.md — Pipeline Context

## Project Overview
custom-logger is a Python logging wrapper library that filters binary data from log messages and injects repository URLs into log formats. It provides a simple interface to configure file and console handlers with automatic binary data filtering.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library only)
- **Docker image**: python:3.12-slim
- **Install deps**: No dependencies required — uses Python standard library only
- **Run**: No runnable entry point — this is a library module, not an application

## Testing
- **Test framework**: pytest (not currently installed/used)
- **Test command**: python -m pytest tests/ -v (tests directory does not exist)
- **Hardware mocks needed**: no
- **Known test issues**: No test suite exists in the repository. Tests would need to be added.

## Pipeline History
- Initial project setup with custom_logger.py library module
- No tests directory created
- No CI/CD pipeline configured

## Known Issues
- No test suite exists — testing capability not implemented
- No setup.py or pyproject.toml for package installation
- No requirements.txt (no external dependencies)

## Notes
- Library provides BinaryFilter class to filter binary data from logs
- get_logger() function creates logger with file and console handlers
- Console handler logs DEBUG and ERROR levels only
- Repository URL is injected into log format strings
- record.msg is bytes and filters it out
- Repository URL is injected into log format strings
- Console handler is added for DEBUG and ERROR levels
- File handler writes to specified log file
