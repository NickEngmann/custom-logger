# test_custom_logger.py
import logging
import os
import tempfile
import unittest
from custom_logger import get_logger, BinaryFilter


class TestBinaryFilter(unittest.TestCase):
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a test message',
            args=(),
            exc_info=None
        )
        self.assertTrue(filter_obj.filter(record))
    
    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        self.assertFalse(filter_obj.filter(record))
    
    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        self.assertFalse(filter_obj.filter(record))


class TestGetLogger(unittest.TestCase):
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            self.assertIsInstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_creates_log_file(self):
        """Test that get_logger creates a log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            logger.info('Test message')
            self.assertTrue(os.path.exists(log_file))
            with open(log_file, 'r') as f:
                content = f.read()
                self.assertIn('Test message', content)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == '__main__':
    unittest.main()
