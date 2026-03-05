# MARISOL.md — Pipeline Context

## Project Overview
custom-logger is a Python logging wrapper library that filters binary data from log messages and injects repository URLs into log formats. It uses only Python standard library (no external dependencies) and provides a BinaryFilter class to skip binary/STREAM messages and a get_logger function to create configured loggers with file and console handlers.

## Build & Run
- **Language**: Python 3.x
- **Framework**: none (standard library only)
- **Docker image**: python:3.12-slim
- **Install deps**: No external dependencies required
- **Run**: No runnable entry point (library only)

## Testing
- **Test framework**: pytest (not currently installed/used)
- **Test command**: python -m pytest tests/ -v (requires tests directory)
- **Hardware mocks needed**: no
- **Known test issues**: No test files exist in the repository. Tests directory is missing.

## Pipeline History
- Initial pipeline run: Verified project structure and source code
- Build status: No build failures (library with no dependencies)
- Test status: No tests to run (tests/ directory does not exist)

## Known Issues
- No test files present in repository
- README.md incorrectly suggests `pip install pytest` as part of installation (pytest is only for testing, not required for library use)

## Notes
- Main source file: custom_logger.py
- Key classes: BinaryFilter (filters binary/STREAM data), get_logger (factory function)
- No external dependencies - uses only Python logging module
- Library does not have a CLI entry point
