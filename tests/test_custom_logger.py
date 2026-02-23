import pytest
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    def test_filter_blocks_binary_data(self):
        """Test that BinaryFilter blocks binary data"""
        filter = BinaryFilter()
        
        # Create a log record with binary message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'binary data',
            args=(),
            exc_info=None
        )
        
        assert filter.filter(record) == False
    
    def test_filter_allows_text_data(self):
        """Test that BinaryFilter allows text data"""
        filter = BinaryFilter()
        
        # Create a log record with text message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='text message',
            args=(),
            exc_info=None
        )
        
        assert filter.filter(record) == True
    
    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks STREAM messages"""
        filter = BinaryFilter()
        
        # Create a log record with STREAM message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        
        assert filter.filter(record) == False


class TestGetLogger:
    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        
        try:
            logger = get_logger(log_file, 'https://example.com/repo')
            assert isinstance(logger, logging.Logger)
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that get_logger has a file handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        
        try:
            logger = get_logger(log_file, 'https://example.com/repo')
            has_file_handler = False
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    has_file_handler = True
                    break
            assert has_file_handler == True
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that get_logger has a console handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            log_file = f.name
        
        try:
            logger = get_logger(log_file, 'https://example.com/repo')
            has_console_handler = False
            for handler in logger.handlers:
                if isinstance(handler, logging.StreamHandler):
                    has_console_handler = True
                    break
            assert has_console_handler == True
        finally:
            os.unlink(log_file)
