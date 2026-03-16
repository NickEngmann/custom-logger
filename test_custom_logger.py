"""Tests for custom_logger module."""
import logging
import pytest
import tempfile
import os
import sys
from unittest.mock import patch, MagicMock
import shutil


def setup_function():
    """Clean up logging handlers before each test."""
    logger = logging.getLogger()
    handlers = logger.handlers[:]
    for handler in handlers:
        logger.removeHandler(handler)


class TestBinaryFilter:
    """Tests for BinaryFilter class."""

    def test_filter_skips_bytes_data(self):
        """Test that binary data (bytes) is filtered out."""
        from custom_logger import BinaryFilter

        bf = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg=b"binary data here",
            args=(),
            exc_info=None
        )
        assert bf.filter(record) is False

    def test_filter_skips_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        from custom_logger import BinaryFilter

        bf = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="STREAM: binary data to console",
            args=(),
            exc_info=None
        )
        assert bf.filter(record) is False

    def test_filter_allows_text_messages(self):
        """Test that regular text messages pass through."""
        from custom_logger import BinaryFilter

        bf = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="This is a regular message",
            args=(),
            exc_info=None
        )
        assert bf.filter(record) is True

    def test_filter_allows_string_binary_literal(self):
        """Test that string containing 'binary' but not 'STREAM' passes through."""
        from custom_logger import BinaryFilter

        bf = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="This is binary text in the log",
            args=(),
            exc_info=None
        )
        assert bf.filter(record) is True

    def test_filter_with_f_string_message(self):
        """Test that f-string messages work correctly."""
        from custom_logger import BinaryFilter

        bf = BinaryFilter()
        msg = "Processing item"
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg=msg,
            args=(),
            exc_info=None
        )
        assert bf.filter(record) is True


class TestGetLogger:
    """Tests for get_logger function."""

    def test_get_logger_creates_file_handler(self):
        """Test that get_logger creates a file handler."""
        from custom_logger import get_logger

        # Clean up any existing handlers
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Check that at least one file handler exists
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) >= 1
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_creates_console_handler(self):
        """Test that get_logger creates a console handler."""
        from custom_logger import get_logger

        # Clean up any existing handlers
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Check that at least one console handler exists
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) >= 1
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_sets_log_level_debug(self):
        """Test that logger is set to DEBUG level."""
        from custom_logger import get_logger

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        from custom_logger import get_logger

        # Clean up any existing handlers
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            repo_url = "https://github.com/NickEngmann/custom-logger"
            logger = get_logger(log_file, repo_url)
            
            # Find our custom file handler (not pytest's captured handler)
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler) and log_file in str(h.baseFilename):
                    file_handler = h
                    break
            
            assert file_handler is not None, "Could not find our file handler"
            formatter = file_handler.formatter
            assert repo_url in formatter._fmt, f"Repo URL '{repo_url}' not in formatter: {formatter._fmt}"
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_applies_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is applied to file handler."""
        from custom_logger import get_logger, BinaryFilter

        # Clean up any existing handlers
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Find our custom file handler
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler) and log_file in str(h.baseFilename):
                    file_handler = h
                    break
            
            assert file_handler is not None, "Could not find our file handler"
            
            # Check that filters are attached
            assert len(file_handler.filters) > 0, "No filters attached to file handler"
            # Verify one of the filters is a BinaryFilter
            assert any(isinstance(f, BinaryFilter) for f in file_handler.filters), \
                "BinaryFilter not found in file handler filters"
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_applies_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler."""
        from custom_logger import get_logger, BinaryFilter

        # Clean up any existing handlers
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Find our custom console handler
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler) and h is not sys.stdout:
                    console_handler = h
                    break
            
            assert console_handler is not None, "Could not find console handler"
            
            # Check that filters are attached
            assert len(console_handler.filters) > 0, "No filters attached to console handler"
            # Verify one of the filters is a BinaryFilter
            assert any(isinstance(f, BinaryFilter) for f in console_handler.filters), \
                "BinaryFilter not found in console handler filters"
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_logs_text_to_file(self):
        """Test that text messages are logged to file."""
        from custom_logger import get_logger

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            logger.info("Test message for file logging")
            
            # Check file contents
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Test message for file logging" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_filters_binary_data_from_file(self):
        """Test that binary data is filtered from file."""
        from custom_logger import get_logger

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            logger.info(b"binary data should be filtered")
            
            # Check file contents - binary should not appear
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "binary" not in content.lower() or "b'" not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_with_different_repo_urls(self):
        """Test get_logger with various repo URL formats."""
        from custom_logger import get_logger

        test_urls = [
            "https://github.com/NickEngmann/custom-logger",
            "https://gitlab.com/example/project",
            "http://localhost:8080/repo",
        ]
        
        for url in test_urls:
            # Clean up any existing handlers before each test
            logger = logging.getLogger()
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
                log_file = f.name
            
            try:
                logger = get_logger(log_file, url)
                
                # Find our custom file handler
                file_handler = None
                for h in logger.handlers:
                    if isinstance(h, logging.FileHandler) and log_file in str(h.baseFilename):
                        file_handler = h
                        break
                
                assert file_handler is not None, "Could not find file handler"
                assert url in file_handler.formatter._fmt, \
                    f"URL '{url}' not in formatter: {file_handler.formatter._fmt}"
            finally:
                if os.path.exists(log_file):
                    os.unlink(log_file)


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_full_logging_workflow(self):
        """Test complete logging workflow with various message types."""
        from custom_logger import get_logger

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Log various message types
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            
            # Verify messages were written to file
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Debug message" in content
            assert "Info message" in content
            assert "Warning message" in content
            assert "Error message" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_binary_filter_integration(self):
        """Test that BinaryFilter works in the full logger setup."""
        from custom_logger import get_logger, BinaryFilter

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Log regular message
            logger.info("Regular message")
            
            # Clear file
            with open(log_file, 'w') as f:
                f.write("")
            
            # Log binary-like messages that should be filtered
            record1 = logging.LogRecord(
                name="test",
                level=logging.INFO,
                pathname="test.py",
                lineno=1,
                msg=b"bytes data",
                args=(),
                exc_info=None
            )
            logger.handle(record1)
            
            record2 = logging.LogRecord(
                name="test",
                level=logging.INFO,
                pathname="test.py",
                lineno=1,
                msg="STREAM: binary output",
                args=(),
                exc_info=None
            )
            logger.handle(record2)
            
            # Verify only regular message was logged
            with open(log_file, 'r') as f:
                content = f.read()
            
            # The filtered messages should not appear
            assert "b'bytes data'" not in content or len(content.strip()) == 0
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_reusability(self):
        """Test that a logger instance can be reused for multiple logs."""
        from custom_logger import get_logger

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            log_file = f.name

        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Multiple log calls
            for i in range(5):
                logger.info(f"Message iteration {i}")
            
            # Verify all messages were logged
            with open(log_file, 'r') as f:
                content = f.read()
            
            for i in range(5):
                assert f"Message iteration {i}" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
