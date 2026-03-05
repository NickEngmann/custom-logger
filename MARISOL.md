# MARISOL.md — Pipeline Context

## Project Overview
A Python logging wrapper library that filters binary data from log messages and injects repository URLs into log formats. The library provides a BinaryFilter class to exclude binary data from logs and a get_logger() function that creates a logger with both file and console handlers, injecting a repository URL into all log entries for traceability.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library only)
- **Docker image**: python:3.12-slim
- **Install deps**: No external dependencies required - uses Python standard library only
- **Run**: No runnable entry point - this is a library module. Import via: from custom_logger import get_logger, BinaryFilter

## Testing
- **Test framework**: None currently configured
- **Test command**: No tests exist - would require pytest or unittest setup
- **Hardware mocks needed**: No
- **Known test issues**: No test infrastructure exists; library functions can be tested manually via Python REPL

## Pipeline History
- Initial project setup with custom_logger.py library module
- Documentation created for README.md and MARISOL.md
- No CI/CD pipeline configured

## Known Issues
- No test suite exists
- No requirements.txt or dependency management
- No CI/CD pipeline configured
- BinaryFilter class filters both bytes objects and messages containing "STREAM" string

## Notes
- Main entry point: get_logger(log_file: str, repo_url: str) -> logging.Logger
- BinaryFilter class extends logging.Filter to exclude binary data
- Repository URL is injected into log format strings using .format()
- Both file and console handlers are configured by default
- Logger level set to DEBUG for both handlers
- No external dependencies required (uses Python standard library only)
