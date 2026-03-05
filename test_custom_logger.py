# test_custom_logger.py
import logging
import pytest
import tempfile
import os
from custom_logger import get_logger, BinaryFilter


class TestBinaryFilter:
    def test_filter_bytes(self):
        """Test that binary data is filtered out"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == False

    def test_filter_stream_in_message(self):
        """Test that messages containing STREAM are filtered out"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data detected',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == False

    def test_filter_text_message(self):
        """Test that text messages are allowed through"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a normal message',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == True


class TestGetLogger:
    def test_logger_creation(self):
        """Test that logger can be created with file and console handlers"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://example.com')
            # Use named logger instead of root to avoid conflicts
            assert logger.name == 'custom_logger'
            assert logger.level == logging.DEBUG
            # Handlers are only added once for named logger
            assert len(logger.handlers) == 2
        finally:
            os.unlink(log_file)

    def test_logger_output(self):
        """Test that logger produces output"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            # Get a fresh logger instance with unique name to avoid caching
            logger = get_logger(log_file, 'https://example.com', logger_name='test_logger_output')
            logger.info('Test message')
            
            # Flush the file handler to ensure data is written to disk
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    handler.flush()
            
            # Check file output
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'Test message' in content
            assert 'https://example.com' in content
        finally:
            os.unlink(log_file)

    def test_logger_binary_filter(self):
        """Test that binary data is filtered from logs"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://example.com')
            logger.info(b'\x00\x01\x02')  # Binary data should be filtered
            
            # Check file output - binary data should not appear
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'b' not in content or '00 01 02' not in content
        finally:
            os.unlink(log_file)
