# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_allows_string_messages(self):
        """Test that BinaryFilter allows string messages through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test_logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a test message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_bytes_messages(self):
        """Test that BinaryFilter blocks bytes messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test_logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"This is binary data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_messages_containing_stream(self):
        """Test that BinaryFilter blocks messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test_logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a STREAM message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_messages_without_stream(self):
        """Test that BinaryFilter allows messages without 'STREAM'."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test_logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a normal message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_bytes_with_stream_in_name(self):
        """Test that BinaryFilter blocks bytes messages regardless of content."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="STREAM_logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"Some data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False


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
        """Test that get_logger adds a file handler."""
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
        """Test that get_logger adds a console handler."""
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

    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the log format includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Get the formatter from the file handler
            file_handler = next(
                h for h in logger.handlers
                if isinstance(h, logging.FileHandler)
            )
            formatter = file_handler.formatter
            
            # Check that the format string contains the repo URL
            # The format is: '%(asctime)s - %(levelname)s - {repo_url} - %(message)s'
            assert repo_url in formatter._fmt
            # Also verify the format has the expected structure
            assert "%(asctime)s" in formatter._fmt
            assert "%(levelname)s" in formatter._fmt
            assert "%(message)s" in formatter._fmt
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_applies_binary_filter(self):
        """Test that the BinaryFilter is applied to handlers."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            # Get the file handler and console handler that we added
            # We need to find them by checking their attributes
            file_handler = None
            console_handler = None
            
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler) and hasattr(handler, 'baseFilename'):
                    file_handler = handler
                elif isinstance(handler, logging.StreamHandler):
                    console_handler = handler
            
            # Check that the file handler has the BinaryFilter
            if file_handler:
                has_binary_filter = any(
                    isinstance(f, BinaryFilter) for f in file_handler.filters
                )
                assert has_binary_filter is True
            
            # Check that the console handler has the BinaryFilter
            if console_handler:
                has_binary_filter = any(
                    isinstance(f, BinaryFilter) for f in console_handler.filters
                )
                assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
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
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_handles_debug_level(self):
        """Test that the logger handles debug level messages."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.debug("Debug message")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Debug message" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_handles_error_level(self):
        """Test that the logger handles error level messages."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.error("Error message")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Error message" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_binary_data_is_filtered(self):
        """Test that binary data is filtered out and not written to log."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info(b"Binary data")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should be filtered out
            assert "Binary data" not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_stream_messages_are_filtered(self):
        """Test that messages containing 'STREAM' are filtered out."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("This is a STREAM message")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM messages should be filtered out
            assert "STREAM" not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_normal_messages_are_logged(self):
        """Test that normal messages are properly logged."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("Normal message")
            logger.debug("Debug message")
            logger.error("Error message")
            
            # Read the log file and check content
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Normal message" in content
            assert "Debug message" in content
            assert "Error message" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
