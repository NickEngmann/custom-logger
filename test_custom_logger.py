# test_custom_logger.py
import unittest
import logging
import tempfile
import os
from custom_logger import get_logger, BinaryFilter

class TestBinaryFilter(unittest.TestCase):
    def test_filter_binary_data(self):
        """Test that binary data is filtered out"""
        filter = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'binary data',
            args=(),
            exc_info=None
        )
        self.assertFalse(filter.filter(record))
    
    def test_filter_text_data(self):
        """Test that text data passes through"""
        filter = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='text data',
            args=(),
            exc_info=None
        )
        self.assertTrue(filter.filter(record))

class TestGetLogger(unittest.TestCase):
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'http://test.repo')
            self.assertIsInstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)
    
    def test_logger_has_file_handler(self):
        """Test that logger has a file handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'http://test.repo')
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            self.assertTrue(has_file_handler)
        finally:
            os.unlink(log_file)
    
    def test_logger_has_console_handler(self):
        """Test that logger has a console handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'http://test.repo')
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            self.assertTrue(has_console_handler)
        finally:
            os.unlink(log_file)

if __name__ == '__main__':
    unittest.main()
