# test_custom_logger.py
import unittest
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter

class TestBinaryFilter(unittest.TestCase):
    def test_filter_allows_text_messages(self):
        """Test that text messages pass through the filter."""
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
    
    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are blocked by the filter."""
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
    
    def test_logger_writes_to_file(self):
        """Test that logger writes messages to the log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            logger.info('Test message')
            logger.handlers.clear()
            
            with open(log_file, 'r') as f:
                content = f.read()
            self.assertIn('Test message', content)
        finally:
            os.unlink(log_file)
    
    def test_logger_handles_bytes_correctly(self):
        """Test that logger handles bytes messages correctly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            logger.info(b'\x00\x01\x02')
            logger.handlers.clear()
            
            # File should be empty or not contain the bytes
            with open(log_file, 'r') as f:
                content = f.read()
            # Bytes should be filtered out
            self.assertNotIn('\x00', content)
        finally:
            os.unlink(log_file)

if __name__ == '__main__':
    unittest.main()
