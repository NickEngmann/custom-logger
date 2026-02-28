# test_custom_logger.py
import logging
import os
import tempfile
import unittest
from custom_logger import get_logger, BinaryFilter


class TestBinaryFilter(unittest.TestCase):
    def test_filter_allows_text_messages(self):
        """Test that BinaryFilter allows text messages through"""
        filter = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        self.assertTrue(filter.filter(record))

    def test_filter_blocks_binary_messages(self):
        """Test that BinaryFilter blocks binary messages"""
        filter = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'This is binary data',
            args=(),
            exc_info=None
        )
        self.assertFalse(filter.filter(record))

    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks messages containing STREAM"""
        filter = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        self.assertFalse(filter.filter(record))


class TestGetLogger(unittest.TestCase):
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            self.assertIsInstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)

    def test_get_logger_has_correct_handlers(self):
        """Test that get_logger has file and console handlers"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            self.assertGreaterEqual(len(logger.handlers), 2)
        finally:
            os.unlink(log_file)

    def test_logger_writes_to_file(self):
        """Test that the logger writes messages to the log file"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            logger.info('Test message')
            logger.handlers[0].flush()
            
            with open(log_file, 'r') as f:
                content = f.read()
            self.assertIn('Test message', content)
        finally:
            os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that the logger filters out binary data"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://test.repo.url')
            logger.info(b'Binary data')
            logger.handlers[0].flush()
            
            with open(log_file, 'r') as f:
                content = f.read()
            # Binary data should not be in the log file
            self.assertNotIn('Binary data', content)
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    unittest.main()
