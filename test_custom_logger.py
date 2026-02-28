# test_custom_logger.py
import logging
import os
import tempfile
import pytest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a text message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"This is binary data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is STREAM data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_messages_without_stream(self):
        """Test that messages without 'STREAM' are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is regular data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert isinstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)

    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True
        finally:
            os.unlink(log_file)

    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True
        finally:
            os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Get the formatter from the file handler
            # Need to find the handler that was created by get_logger (not pytest's)
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler):
                    # Check if this is the handler we created by checking baseFilename
                    if hasattr(h, 'baseFilename') and h.baseFilename == log_file:
                        file_handler = h
                        break
            
            assert file_handler is not None, "File handler not found"
            
            formatter = file_handler.formatter
            # Check that the formatter's format string contains the repo URL
            assert hasattr(formatter, '_fmt')
            assert repo_url in formatter._fmt
        finally:
            os.unlink(log_file)

    def test_logger_writes_to_file(self):
        """Test that the logger writes messages to the log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("Test message")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Test message" in content
            assert "https://github.com/test/repo" in content
        finally:
            os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that binary data is filtered out and not logged."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info(b"Binary data")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log
            assert b"Binary data".decode() not in content
        finally:
            os.unlink(log_file)

    def test_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("STREAM data should be filtered")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the log
            assert "STREAM" not in content
        finally:
            os.unlink(log_file)


class TestLoggerIntegration:
    """Integration tests for the custom logger."""

    def test_logger_with_different_log_levels(self):
        """Test that different log levels work correctly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Debug message" in content
            assert "Info message" in content
            assert "Warning message" in content
            assert "Error message" in content
            assert "Critical message" in content
        finally:
            os.unlink(log_file)

    def test_logger_multiple_messages(self):
        """Test that multiple messages are logged correctly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            for i in range(5):
                logger.info(f"Message {i}")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            for i in range(5):
                assert f"Message {i}" in content
        finally:
            os.unlink(log_file)
