# MARISOL.md — Pipeline Context

## Project Overview
custom-logger is a Python logging wrapper library that provides a custom logger with binary data filtering capabilities. It adds repository URLs to log formats and filters out binary data from being logged. The library uses only Python standard library modules (logging) with no external dependencies.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library only - logging module)
- **Docker image**: python:3.12-slim
- **Install deps**: No external dependencies required (uses only Python standard library)
- **Run**: No runnable entry point - this is a module-only package. Import and use via: from custom_logger import get_logger

## Testing
- **Test framework**: None (no tests directory exists)
- **Test command**: N/A - no test files present
- **Hardware mocks needed**: No
- **Known test issues**: None - project has no test suite

## Pipeline History
- Initial pipeline run: Verified project structure and documentation accuracy
- Documentation review: Identified gaps in README.md examples and MARISOL.md factual claims

## Known Issues
- No test suite exists for the project
- README.md usage example does not demonstrate BinaryFilter class usage or Multiple Log Handlers configuration

## Notes
- Main entry point is get_logger() function in custom_logger.py
- BinaryFilter class checks if log messages are bytes type or contain "STREAM" keyword
- Repository URL is included in log format for traceability
- Multiple log handlers are configured: FileHandler and StreamHandler
- Each handler has its own BinaryFilter instance
- Logger level is set to DEBUG
- No external dependencies required
