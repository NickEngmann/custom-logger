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
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'\x00\x01\x02 binary data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is STREAM data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_stream_in_substring(self):
        """Test that 'STREAM' anywhere in message blocks it."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='PRE_STREAM_POST',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_empty_string(self):
        """Test that empty string messages are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_numeric_messages(self):
        """Test that numeric messages are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=12345,
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_get_logger_sets_correct_level(self):
        """Test that the logger is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console (Stream) handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the log format includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(tmp_path, repo_url)
            
            # Get the formatter from the file handler
            file_handler = next(
                (h for h in logger.handlers if isinstance(h, logging.FileHandler)),
                None
            )
            assert file_handler is not None
            
            formatter = file_handler.formatter
            assert formatter is not None
            
            # Check that the format string contains the repo URL
            # The formatter might be wrapped, so check both _fmt and fmt
            format_str = getattr(formatter, '_fmt', None) or getattr(formatter, 'fmt', None)
            assert format_str is not None
            
            # Also verify by actually logging and checking the output
            logger.info('test message')
            
            with open(tmp_path, 'r') as f:
                content = f.read()
            
            assert repo_url in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_logger_filters_binary_data(self):
        """Test that the logger actually filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            
            # Log binary data
            logger.debug(b'\x00\x01\x02 binary')
            
            # Log text data
            logger.debug('text message')
            
            # Read the log file
            with open(tmp_path, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log
            assert b'\x00' not in content.encode() if content else True
            # Text data should be in the log
            assert 'text message' in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/test/repo')
            
            # Log STREAM message
            logger.debug('This is STREAM data')
            
            # Log normal message
            logger.debug('normal message')
            
            # Read the log file
            with open(tmp_path, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the log
            assert 'STREAM' not in content
            # Normal message should be in the log
            assert 'normal message' in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_full_logging_workflow(self):
        """Test a complete logging workflow with various message types."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            repo_url = 'https://github.com/NickEngmann/custom-logger'
            logger = get_logger(tmp_path, repo_url)
            
            # Log various types of messages
            logger.info('Application started')
            logger.debug('Debug information')
            logger.warning('Warning message')
            logger.error('Error message')
            logger.critical('Critical message')
            logger.debug(b'binary data that should be filtered')
            logger.debug('STREAM: this should also be filtered')
            
            # Read and verify log file contents
            with open(tmp_path, 'r') as f:
                content = f.read()
            
            # Verify text messages are present
            assert 'Application started' in content
            assert 'Debug information' in content
            assert 'Warning message' in content
            assert 'Error message' in content
            assert 'Critical message' in content
            
            # Verify binary and stream data are filtered
            assert 'binary data that should be filtered' not in content
            assert 'STREAM' not in content
            
            # Verify repo URL is in the format
            assert repo_url in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
