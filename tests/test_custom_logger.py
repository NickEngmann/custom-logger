import pytest
import logging
import io
import os
import tempfile
from unittest.mock import patch, MagicMock

# Import the module to test
import custom_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_skips_bytes_data(self):
        """Test that binary data (bytes) is filtered out."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02\x03',
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is False

    def test_filter_skips_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM: binary data',
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is False

    def test_filter_allows_text_messages(self):
        """Test that normal text messages are allowed through."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a normal log message',
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is True

    def test_filter_allows_string_with_stream_substring(self):
        """Test that messages containing 'stream' (lowercase) are allowed."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This stream is flowing',
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is True

    def test_filter_with_none_msg(self):
        """Test filtering with None message."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=None,
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is True

    def test_filter_with_integer_msg(self):
        """Test filtering with integer message."""
        filter_instance = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=12345,
            args=(),
            exc_info=None
        )
        assert filter_instance.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            assert isinstance(logger, logging.Logger)
            assert logger.name == 'custom_logger'
        finally:
            os.unlink(log_file)

    def test_get_logger_sets_debug_level(self):
        """Test that the logger is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the log format includes the repository URL."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://github.com/NickEngmann/custom-logger"
            logger = custom_logger.get_logger(log_file, repo_url)
            
            # Get the formatters from handlers
            for handler in logger.handlers:
                formatter = handler.formatter
                if formatter:
                    # Create a test record and format it
                    record = logging.LogRecord(
                        name='test',
                        level=logging.INFO,
                        pathname='test.py',
                        lineno=1,
                        msg='Test message',
                        args=(),
                        exc_info=None
                    )
                    formatted = formatter.format(record)
                    assert repo_url in formatted
        finally:
            os.unlink(log_file)

    def test_get_logger_creates_file_handler(self):
        """Test that a file handler is created."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) == 1
            assert file_handlers[0].baseFilename == log_file
        finally:
            os.unlink(log_file)

    def test_get_logger_creates_console_handler(self):
        """Test that a console handler is created."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            # Check for handlers that are NOT FileHandlers (console handlers)
            non_file_handlers = [h for h in logger.handlers if not isinstance(h, logging.FileHandler)]
            assert len(non_file_handlers) == 1
        finally:
            os.unlink(log_file)

    def test_get_logger_adds_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is added to file handler."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    # Check that the handler has filters
                    assert len(handler.filters) > 0
                    # Verify at least one filter is a BinaryFilter
                    has_binary_filter = any(isinstance(f, custom_logger.BinaryFilter) for f in handler.filters)
                    assert has_binary_filter
        finally:
            os.unlink(log_file)

    def test_get_logger_adds_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is added to console handler."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            for handler in logger.handlers:
                if isinstance(handler, logging.StreamHandler):
                    # Check that the handler has filters
                    assert len(handler.filters) > 0
                    # Verify at least one filter is a BinaryFilter
                    has_binary_filter = any(isinstance(f, custom_logger.BinaryFilter) for f in handler.filters)
                    assert has_binary_filter
        finally:
            os.unlink(log_file)

    def test_get_logger_console_handler_debug_level(self):
        """Test that console handler is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            # Check for handlers that are NOT FileHandlers (console handlers)
            for handler in logger.handlers:
                if not isinstance(handler, logging.FileHandler):
                    assert handler.level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_get_logger_logs_text_to_file(self):
        """Test that text messages are logged to file."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            logger.info("Test message")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Test message" in content
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_binary_data_from_file(self):
        """Test that binary data is filtered from file logs."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            logger.info(b'\x00\x01\x02\x03')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not appear in the log
            assert b'\x00\x01\x02\x03'.decode('utf-8', errors='ignore') not in content
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_stream_messages_from_file(self):
        """Test that STREAM messages are filtered from file logs."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            logger.info("STREAM: binary data")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM messages should not appear in the log
            assert "STREAM: binary data" not in content
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_binary_data_from_console(self):
        """Test that binary data is filtered from console logs."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Capture console output
            console_output = io.StringIO()
            logger.handlers[1].stream = console_output
            
            logger.info(b'\x00\x01\x02\x03')
            
            # Binary data should not appear in console output
            assert b'\x00\x01\x02\x03'.decode('utf-8', errors='ignore') not in console_output.getvalue()
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_stream_messages_from_console(self):
        """Test that STREAM messages are filtered from console logs."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Capture console output
            console_output = io.StringIO()
            logger.handlers[1].stream = console_output
            
            logger.info("STREAM: binary data")
            
            # STREAM messages should not appear in console output
            assert "STREAM: binary data" not in console_output.getvalue()
        finally:
            os.unlink(log_file)

    def test_get_logger_different_repo_urls(self):
        """Test that different repo URLs are properly included in logs."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            repo_url = "https://example.com/my-repo"
            logger = custom_logger.get_logger(log_file, repo_url)
            logger.info("Test message")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert repo_url in content
        finally:
            os.unlink(log_file)

    def test_get_logger_multiple_log_levels(self):
        """Test that different log levels work correctly."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Debug message" in content
            assert "Info message" in content
            assert "Warning message" in content
            assert "Error message" in content
            assert "Critical message" in content
        finally:
            os.unlink(log_file)

    def test_get_logger_with_exception(self):
        """Test that exceptions are logged correctly."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            try:
                raise ValueError("Test exception")
            except ValueError:
                logger.exception("An error occurred")
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "An error occurred" in content
            assert "ValueError" in content
        finally:
            os.unlink(log_file)

    def test_get_logger_cleans_up_handlers(self):
        """Test that handlers are properly added to logger."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = custom_logger.get_logger(log_file, "https://github.com/NickEngmann/custom-logger")
            
            # Should have exactly 2 handlers (file and console)
            assert len(logger.handlers) == 2
            
            # One should be FileHandler, one should be StreamHandler
            handler_types = [type(h).__name__ for h in logger.handlers]
            assert 'FileHandler' in handler_types
            assert 'StreamHandler' in handler_types
        finally:
            os.unlink(log_file)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
