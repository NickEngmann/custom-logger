# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through."""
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

    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are blocked."""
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

    def test_filter_allows_stream_in_substring(self):
        """Test that 'STREAM' in a substring blocks the message."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Processing STREAM content here",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_empty_message(self):
        """Test that empty string messages are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_none_args(self):
        """Test that messages with None args work correctly."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Normal message",
            args=None,
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(log_file):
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
            if os.path.exists(log_file):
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
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Get the formatter from the file handler
            file_handler = next(
                (h for h in logger.handlers if isinstance(h, logging.FileHandler)),
                None
            )
            assert file_handler is not None
            
            # Check that the formatter contains the repo URL by checking the format string
            formatter = file_handler.formatter
            # The format string should contain the repo URL
            assert repo_url in formatter._fmt or repo_url in str(formatter)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_sets_level_to_debug(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_with_binary_filter_on_file_handler(self):
        """Test that the file handler has BinaryFilter applied."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Find the file handler (FileHandler)
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler):
                    file_handler = h
                    break
            
            assert file_handler is not None
            
            # Check that the file handler has filters
            assert len(file_handler.filters) > 0
            
            # Check that one of the filters is a BinaryFilter
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in file_handler.filters
            )
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_with_binary_filter_on_console_handler(self):
        """Test that the console handler has BinaryFilter applied."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Find the console handler (StreamHandler)
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler):
                    console_handler = h
                    break
            
            assert console_handler is not None
            
            # Check that the console handler has filters
            assert len(console_handler.filters) > 0
            
            # Check that one of the filters is a BinaryFilter
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in console_handler.filters
            )
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that the logger actually filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Log a binary message
            logger.info(b"This is binary data")
            
            # Log a text message
            logger.info("This is text data")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log
            assert b"This is binary data".decode() not in content
            # Text data should be in the log
            assert "This is text data" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Log a STREAM message
            logger.info("Processing STREAM content")
            
            # Log a normal message
            logger.info("Normal processing")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the log
            assert "Processing STREAM content" not in content
            # Normal message should be in the log
            assert "Normal processing" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_full_workflow(self):
        """Test a complete logging workflow."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://github.com/NickEngmann/custom-logger"
            logger = get_logger(log_file, repo_url)
            
            # Log various types of messages
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
            
            # Log filtered messages
            logger.info(b"Binary data")
            logger.info("STREAM data here")
            
            # Read and verify the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Verify text messages are present
            assert "Debug message" in content
            assert "Info message" in content
            assert "Warning message" in content
            assert "Error message" in content
            assert "Critical message" in content
            
            # Verify repo URL is in the log
            assert repo_url in content
            
            # Verify filtered messages are not present
            assert "Binary data" not in content
            assert "STREAM data here" not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
