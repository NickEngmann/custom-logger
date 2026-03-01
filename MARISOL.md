# MARISOL.md — Pipeline Context

## Project Overview
A custom Python logging wrapper that filters binary data and includes repo URL in log format. The project provides a get_logger function that creates a logger with both file and console handlers, using a BinaryFilter to prevent binary data and 'STREAM' messages from being logged.

## Build & Run
- **Language**: Python 3.12
- **Framework**: Standard library logging module
- **Docker image**: python:3.12-slim
- **Install deps**: pip install pytest 2>&1 | tail -3
- **Run**: No runnable entry point - this is a library module

## Testing
- **Test framework**: pytest
- **Test command**: python -m pytest tests/ -v
- **Hardware mocks needed**: No
- **Known test issues**: None identified

## Pipeline History
- Initial pipeline setup with pytest testing framework
- Docker image: python:3.12-slim
- Test PR: https://github.com/NickEngmann/custom-logger/pull/68

## Known Issues
- None identified

## Notes
- The BinaryFilter class filters out bytes objects and messages containing 'STREAM'
- The logger includes the repo URL in the log format
- Both file and console handlers use the same formatter and filter
- Log level is set to DEBUG for the logger and console handler