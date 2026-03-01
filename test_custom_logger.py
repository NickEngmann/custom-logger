# test_custom_logger.py
import logging
import os
import tempfile
import unittest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter(unittest.TestCase):
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='This is a text message', args=None, exc_info=None
        )
        self.assertTrue(filter_obj.filter(record))

    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg=b'This is binary data', args=None, exc_info=None
        )
        self.assertFalse(filter_obj.filter(record))

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='This is STREAM data', args=None, exc_info=None
        )
        self.assertFalse(filter_obj.filter(record))


class TestGetLogger(unittest.TestCase):
    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmpfile:
            tmpfile.close()
            logger = get_logger(tmpfile.name, 'https://github.com/test/repo')
            self.assertIsInstance(logger, logging.Logger)
            os.unlink(tmpfile.name)

    def test_get_logger_adds_handlers(self):
        """Test that get_logger adds file and console handlers."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmpfile:
            tmpfile.close()
            logger = get_logger(tmpfile.name, 'https://github.com/test/repo')
            self.assertGreaterEqual(len(logger.handlers), 2)
            os.unlink(tmpfile.name)

    def test_logger_writes_to_file(self):
        """Test that the logger writes messages to the file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmpfile:
            tmpfile.close()
            logger = get_logger(tmpfile.name, 'https://github.com/test/repo')
            logger.info('Test message')
            logger.handlers[0].flush()
            
            with open(tmpfile.name, 'r') as f:
                content = f.read()
            
            self.assertIn('Test message', content)
            os.unlink(tmpfile.name)

    def test_logger_blocks_binary_to_file(self):
        """Test that binary messages are blocked from file output."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmpfile:
            tmpfile.close()
            logger = get_logger(tmpfile.name, 'https://github.com/test/repo')
            logger.info(b'Binary data')
            logger.handlers[0].flush()
            
            with open(tmpfile.name, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the file
            self.assertNotIn('Binary', content)
            os.unlink(tmpfile.name)


if __name__ == '__main__':
    unittest.main()
