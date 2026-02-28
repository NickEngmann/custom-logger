import unittest
import tempfile
import os
import logging
from custom_logger import get_logger, BinaryFilter

class TestBinaryFilter(unittest.TestCase):
    def test_filter_binary_data(self):
        """Test that BinaryFilter filters out binary data"""
        filter = BinaryFilter()
        
        # Create a mock record with binary message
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
    
    def test_filter_string_data(self):
        """Test that BinaryFilter allows string messages"""
        filter = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='string message',
            args=(),
            exc_info=None
        )
        self.assertTrue(filter.filter(record))

class TestGetLogger(unittest.TestCase):
    def test_get_logger_creates_file_handler(self):
        """Test that get_logger creates a file handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        
        try:
            logger = get_logger(log_file, 'http://test.repo')
            self.assertEqual(len(logger.handlers), 2)  # file + console
            
            # Test logging works
            logger.info('Test message')
            
            # Verify file was created/written
            self.assertTrue(os.path.exists(log_file))
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_levels(self):
        """Test that logger handles different log levels"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        
        try:
            logger = get_logger(log_file, 'http://test.repo')
            logger.debug('Debug message')
            logger.info('Info message')
            logger.error('Error message')
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

if __name__ == '__main__':
    unittest.main()
