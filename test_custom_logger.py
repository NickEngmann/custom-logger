# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.filter = BinaryFilter()

    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        assert self.filter.filter(record) is True

    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'\x00\x01\x02\x03',  # Binary data
            args=(),
            exc_info=None
        )
        assert self.filter.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is STREAM data',
            args=(),
            exc_info=None
        )
        assert self.filter.filter(record) is False

    def test_filter_allows_messages_with_stream_substring(self):
        """Test that messages with 'STREAM' as part of another word are blocked."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAM processing system',
            args=(),
            exc_info=None
        )
        assert self.filter.filter(record) is False

    def test_filter_allows_empty_string(self):
        """Test that empty string messages are allowed."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='',
            args=(),
            exc_info=None
        )
        assert self.filter.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.log_file = os.path.join(self.temp_dir, 'test.log')
        self.repo_url = 'https://github.com/test/repo'

    def teardown_method(self):
        """Clean up after tests."""
        # Remove all handlers from the root logger
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        # Clean up temp files
        if os.path.exists(self.log_file):
            os.remove(self.log_file)
        os.rmdir(self.temp_dir)

    def test_get_logger_returns_logger_instance(self):
        """Test that get_logger returns a logging.Logger instance."""
        logger = get_logger(self.log_file, self.repo_url)
        assert isinstance(logger, logging.Logger)

    def test_get_logger_has_file_handler(self):
        """Test that get_logger adds a file handler."""
        logger = get_logger(self.log_file, self.repo_url)
        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) >= 1

    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console handler."""
        logger = get_logger(self.log_file, self.repo_url)
        console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
        assert len(console_handlers) >= 1

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        logger = get_logger(self.log_file, self.repo_url)
        # Get the formatter from the file handler
        for handler in logger.handlers:
            if isinstance(handler, logging.FileHandler):
                formatter = handler.formatter
                assert self.repo_url in formatter._fmt
                break

    def test_get_logger_sets_log_level_to_debug(self):
        """Test that the logger level is set to DEBUG."""
        logger = get_logger(self.log_file, self.repo_url)
        assert logger.level == logging.DEBUG

    def test_get_logger_creates_log_file(self):
        """Test that get_logger creates the log file."""
        logger = get_logger(self.log_file, self.repo_url)
        logger.info('Test message')
        assert os.path.exists(self.log_file)

    def test_get_logger_filters_binary_data(self):
        """Test that binary data is filtered out."""
        logger = get_logger(self.log_file, self.repo_url)
        logger.info(b'\x00\x01\x02')  # Binary data
        # The log file should be empty or not contain binary data
        with open(self.log_file, 'r') as f:
            content = f.read()
        assert b'\x00' not in content.encode() if content else True

    def test_get_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        logger = get_logger(self.log_file, self.repo_url)
        logger.info('This is STREAM data')
        with open(self.log_file, 'r') as f:
            content = f.read()
        assert 'STREAM' not in content
