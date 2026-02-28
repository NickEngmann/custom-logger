# test_custom_logger.py
import logging
import os
import tempfile
import unittest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter(unittest.TestCase):
    """Tests for the BinaryFilter class."""

    def setUp(self):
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
        self.assertTrue(self.filter.filter(record))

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
        self.assertFalse(self.filter.filter(record))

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
        self.assertFalse(self.filter.filter(record))

    def test_filter_allows_partial_stream_in_message(self):
        """Test that 'STREAM' substring triggers block."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='Some STREAM content here',
            args=(),
            exc_info=None
        )
        self.assertFalse(self.filter.filter(record))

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
        self.assertTrue(self.filter.filter(record))


class TestGetLogger(unittest.TestCase):
    """Tests for the get_logger function."""

    def setUp(self):
        # Clean up any existing handlers
        logging.root.handlers = []

    def tearDown(self):
        # Clean up after each test
        logging.root.handlers = []

    def test_get_logger_returns_logger_instance(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            self.assertIsInstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)

    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            self.assertTrue(has_file_handler)
        finally:
            os.unlink(log_file)

    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            self.assertTrue(has_console_handler)
        finally:
            os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Get the formatter from the file handler
            file_handler = next(
                (h for h in logger.handlers if isinstance(h, logging.FileHandler)),
                None
            )
            self.assertIsNotNone(file_handler)
            
            formatter = file_handler.formatter
            self.assertIsNotNone(formatter)
            
            # Check that the format string contains the repo URL
            self.assertIn(repo_url, formatter._fmt)
        finally:
            os.unlink(log_file)

    def test_get_logger_sets_log_level_to_debug(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            self.assertEqual(logger.level, logging.DEBUG)
        finally:
            os.unlink(log_file)

    def test_get_logger_applies_filter_to_file_handler(self):
        """Test that BinaryFilter is applied to file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            file_handler = next(
                (h for h in logger.handlers if isinstance(h, logging.FileHandler)),
                None
            )
            self.assertIsNotNone(file_handler)
            
            # Check that the file handler has the BinaryFilter
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in file_handler.filters
            )
            self.assertTrue(has_binary_filter)
        finally:
            os.unlink(log_file)

    def test_get_logger_applies_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            console_handler = next(
                (h for h in logger.handlers if isinstance(h, logging.StreamHandler)),
                None
            )
            self.assertIsNotNone(console_handler)
            
            # Check that the console handler has the BinaryFilter
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in console_handler.filters
            )
            self.assertTrue(has_binary_filter)
        finally:
            os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that the logger actually filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Log binary data
            logger.info(b'\x00\x01\x02')
            
            # Log text data
            logger.info('This is text')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log
            self.assertNotIn(b'\x00\x01\x02'.decode('utf-8', errors='ignore'), content)
            # Text data should be in the log
            self.assertIn('This is text', content)
        finally:
            os.unlink(log_file)

    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Log STREAM message
            logger.info('This is STREAM data')
            
            # Log normal message
            logger.info('This is normal')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the log
            self.assertNotIn('STREAM', content)
            # Normal message should be in the log
            self.assertIn('This is normal', content)
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    unittest.main()
