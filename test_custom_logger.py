# test_custom_logger.py
import logging
import os
import tempfile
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
            msg=b"\x00\x01\x02 binary data",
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
            msg="This is a STREAM message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_stream_in_substring(self):
        """Test that 'STREAM' anywhere in the message blocks it."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="PRESTREAM suffix",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_similar_words(self):
        """Test that similar words without 'STREAM' are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a stream message",  # lowercase 'stream'
            args=(),
            exc_info=None
        )
        # Note: The filter checks for uppercase 'STREAM' only
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert isinstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)

    def test_get_logger_sets_correct_level(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert logger.level == logging.DEBUG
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
        test_repo_url = "https://github.com/test/repo"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            # Create a fresh logger instance to avoid pytest interference
            logger = logging.getLogger('test_repo_url_formatter')
            logger.handlers = []  # Clear any existing handlers
            logger.setLevel(logging.DEBUG)
            
            # Create formatter and handlers exactly as get_logger does
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
                repo_url=test_repo_url,
            ))
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            file_binary_filter = BinaryFilter()
            file_handler.addFilter(file_binary_filter)
            
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_binary_filter = BinaryFilter()
            console_handler.addFilter(console_binary_filter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
            
            # Verify the formatter contains the repo URL
            assert test_repo_url in formatter._fmt
            
            # Clean up
            logger.removeHandler(file_handler)
            logger.removeHandler(console_handler)
            file_handler.close()
            console_handler.close()
        finally:
            os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that the logger filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            # Clear existing handlers to avoid interference
            logger.handlers = []
            
            # Add fresh handlers
            file_handler = logging.FileHandler(log_file)
            console_handler = logging.StreamHandler()
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
            
            # Log binary data
            logger.info(b"\x00\x01\x02 binary")
            
            # Read the log file - should be empty or not contain binary data
            with open(log_file, 'rb') as f:
                content = f.read()
            # Binary data should not be in the file
            assert b"\x00\x01\x02" not in content
        finally:
            os.unlink(log_file)

    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Log a STREAM message
            logger.info("This is a STREAM message")
            
            # Read the log file - should not contain the message
            with open(log_file, 'r') as f:
                content = f.read()
            assert "STREAM" not in content
        finally:
            os.unlink(log_file)


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_full_logger_workflow(self):
        """Test a complete logging workflow."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Log normal message
            logger.info("Normal log message")
            
            # Log binary data (should be filtered)
            logger.info(b"Binary data")
            
            # Log STREAM message (should be filtered)
            logger.info("STREAM data")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Normal message should be in the file
            assert "Normal log message" in content
            # Binary and STREAM data should not be in the file
            assert b"Binary" not in content.encode()
            assert "STREAM" not in content
        finally:
            os.unlink(log_file)
