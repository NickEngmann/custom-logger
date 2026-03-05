# MARISOL.md — Pipeline Context

## Project Overview
This is a Python logging wrapper library that filters binary data from log messages and injects repository URLs into log output. It provides a custom logger class with binary data filtering capabilities and configurable handlers for file and console output.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library logging module)
- **Docker image**: python:3.12-slim
- **Install deps**: No external dependencies required — uses only Python standard library
- **Run**: No runnable entry point — this is a library module (import via `from custom_logger import get_logger`)

## Testing
- **Test framework**: pytest (available but not included in repo)
- **Test command**: python -m pytest tests/ -v (tests directory does not exist)
- **Hardware mocks needed**: no
- **Known test issues**: No test files present in the repository

## Pipeline History
No pipeline history available — this is initial documentation.

## Known Issues
- No test files present in the repository
- No requirements.txt or dependency files (not needed — uses standard library only)
- Library has no runnable entry point (it's a module, not an application)

## Notes
- Main source file: custom_logger.py
- Uses Python standard library logging module
- BinaryFilter class filters out binary data from log messages
- get_logger() function creates configured logger with file and console handlers
- Repository URL is injected into log messages via custom formatter
- No external dependencies required
