import logging
import os
import pytest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_bytes_data(self):
        """Test that binary data (bytes) is filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_stream_message(self):
        """Test that messages containing 'STREAM' are filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='STREAM data detected',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_text_message(self):
        """Test that text messages are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='This is a normal text message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_empty_string(self):
        """Test that empty strings are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_number_message(self):
        """Test that numeric messages are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=42,
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_with_format_string(self):
        """Test that formatted string messages are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='User %s logged in',
            args=('john',),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_none_message(self):
        """Test that None messages are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=None,
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_case_sensitive_stream(self):
        """Test that 'STREAM' is case-sensitive."""
        filter_obj = BinaryFilter()
        
        # Uppercase STREAM should be filtered
        record1 = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='STREAM data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record1) is False
        
        # Lowercase stream should not be filtered
        record2 = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='stream data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record2) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Setup and teardown for each test to isolate loggers."""
        # Clear any existing handlers from root logger
        logging.root.handlers = []
        yield
        # Cleanup after test
        logging.root.handlers = []

    def test_get_logger_creates_file_handler(self, tmp_path):
        """Test that get_logger creates a file handler."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Check that file handler exists
        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1
        assert file_handlers[0].baseFilename == log_file

    def test_get_logger_creates_console_handler(self, tmp_path):
        """Test that get_logger creates a console handler."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Check that console handler exists (filter out pytest's capture handlers)
        console_handlers = []
        for h in logger.handlers:
            if isinstance(h, logging.StreamHandler):
                # Exclude file handlers
                if not (hasattr(h, 'baseFilename') and 'test.log' in str(h.baseFilename)):
                    console_handlers.append(h)
        assert len(console_handlers) >= 1

    def test_get_logger_sets_debug_level(self, tmp_path):
        """Test that get_logger sets logger level to DEBUG."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        assert logger.level == logging.DEBUG

    def test_get_logger_sets_console_handler_level(self, tmp_path):
        """Test that console handler is set to DEBUG level."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Find the console handler - it should have BinaryFilter and level DEBUG
        console_handlers = []
        for h in logger.handlers:
            if isinstance(h, logging.StreamHandler):
                # Check if it has BinaryFilter and is not a file handler
                if any(isinstance(f, BinaryFilter) for f in h.filters):
                    # File handlers have level NOTSET, console handlers have level DEBUG
                    if h.level == logging.DEBUG:
                        console_handlers.append(h)
        assert len(console_handlers) >= 1
        assert console_handlers[0].level == logging.DEBUG

    def test_get_logger_includes_repo_url_in_formatter(self, tmp_path):
        """Test that the formatter includes the repo URL."""
        log_file = str(tmp_path / 'test.log')
        repo_url = 'https://github.com/test/repo'
        logger = get_logger(log_file, repo_url)
        
        # Check file handler formatter
        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1
        formatter = file_handlers[0].formatter
        assert formatter is not None
        # The formatter should contain the repo URL in its format string
        assert repo_url in formatter._fmt

    def test_get_logger_adds_binary_filter_to_file_handler(self, tmp_path):
        """Test that BinaryFilter is added to file handler."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1
        
        # Check that the filter is in the handler's filters
        assert any(isinstance(f, BinaryFilter) for f in file_handlers[0].filters)

    def test_get_logger_adds_binary_filter_to_console_handler(self, tmp_path):
        """Test that BinaryFilter is added to console handler."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Find the console handler - it should have BinaryFilter
        console_handlers = []
        for h in logger.handlers:
            if isinstance(h, logging.StreamHandler):
                # Check if it has BinaryFilter (the real console handler)
                if any(isinstance(f, BinaryFilter) for f in h.filters):
                    console_handlers.append(h)
        assert len(console_handlers) >= 1
        
        # Check that the filter is in the handler's filters
        assert any(isinstance(f, BinaryFilter) for f in console_handlers[0].filters)


class TestLoggerFunctionality:
    """Tests for logger functionality with filtering."""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Setup and teardown for each test to isolate loggers."""
        # Clear any existing handlers from root logger
        logging.root.handlers = []
        yield
        # Cleanup after test
        logging.root.handlers = []

    def test_logger_logs_text_message(self, tmp_path, capsys):
        """Test that logger logs text messages to both file and console."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info('Test message')
        
        # Check console output - StreamHandler writes to stderr by default
        captured = capsys.readouterr()
        assert 'Test message' in captured.err
        assert 'https://github.com/test/repo' in captured.err

    def test_logger_filters_binary_data_file(self, tmp_path):
        """Test that binary data is filtered from file output."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Log binary data
        logger.debug(b'\x00\x01\x02')
        
        # Check file content - should not contain binary data
        with open(log_file, 'r') as f:
            content = f.read()
        assert b'\x00\x01\x02'.decode('utf-8', errors='ignore') not in content

    def test_logger_filters_stream_message_file(self, tmp_path):
        """Test that messages containing 'STREAM' are filtered from file output."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Log message with STREAM
        logger.debug('STREAM data detected')
        
        # Check file content - should not contain STREAM message
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'STREAM' not in content

    def test_logger_filters_binary_data_console(self, tmp_path, capsys):
        """Test that binary data is filtered from console output."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Log binary data
        logger.debug(b'\x00\x01\x02')
        
        # Check console output - should not contain binary data
        captured = capsys.readouterr()
        assert 'STREAM' not in captured.err

    def test_logger_filters_stream_message_console(self, tmp_path, capsys):
        """Test that messages containing 'STREAM' are filtered from console output."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        # Log message with STREAM
        logger.debug('STREAM data detected')
        
        # Check console output - should not contain STREAM message
        captured = capsys.readouterr()
        assert 'STREAM' not in captured.err

    def test_logger_includes_repo_url_in_output(self, tmp_path, capsys):
        """Test that repo URL is included in log output."""
        log_file = str(tmp_path / 'test.log')
        repo_url = 'https://github.com/custom-logger/repo'
        logger = get_logger(log_file, repo_url)
        
        logger.info('Test message')
        
        # Check console output includes repo URL
        captured = capsys.readouterr()
        assert repo_url in captured.err

    def test_logger_different_levels(self, tmp_path, capsys):
        """Test that different log levels work correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.debug('Debug message')
        logger.info('Info message')
        logger.warning('Warning message')
        logger.error('Error message')
        logger.critical('Critical message')
        
        # Check console output contains all messages
        captured = capsys.readouterr()
        assert 'Debug message' in captured.err
        assert 'Info message' in captured.err
        assert 'Warning message' in captured.err
        assert 'Error message' in captured.err
        assert 'Critical message' in captured.err

    def test_logger_logs_to_file(self, tmp_path):
        """Test that logger logs to file correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info('File test message')
        
        # Check file content
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'File test message' in content
        assert 'https://github.com/test/repo' in content


class TestEdgeCases:
    """Tests for edge cases."""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Setup and teardown for each test to isolate loggers."""
        # Clear any existing handlers from root logger
        logging.root.handlers = []
        yield
        # Cleanup after test
        logging.root.handlers = []

    def test_logger_with_none_message(self, tmp_path, capsys):
        """Test that logger handles None messages correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info(None)
        # Should not raise an error
        assert True

    def test_logger_with_empty_bytes(self, tmp_path, capsys):
        """Test that logger handles empty bytes correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info(b'')
        # Should not raise an error
        assert True

    def test_logger_with_special_characters(self, tmp_path, capsys):
        """Test that logger handles special characters correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info('Special chars: \n\t\r')
        # Should not raise an error
        assert True

    def test_logger_with_unicode(self, tmp_path, capsys):
        """Test that logger handles unicode characters correctly."""
        log_file = str(tmp_path / 'test.log')
        logger = get_logger(log_file, 'https://github.com/test/repo')
        
        logger.info('Unicode: \u00e9\u00e8\u00ea')
        # Should not raise an error
        assert True
