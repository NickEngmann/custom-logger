# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test BinaryFilter with bytes message"""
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
    assert filter.filter(record) == False

def test_binary_filter_with_stream():
    """Test BinaryFilter with STREAM in message"""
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
    assert filter.filter(record) == False

def test_binary_filter_with_text():
    """Test BinaryFilter with normal text message"""
    filter = BinaryFilter()
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='This is a normal message',
        args=(),
        exc_info=None
    )
    assert filter.filter(record) == True

def test_get_logger_creates_handlers():
    """Test that get_logger creates file and console handlers"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        
        # Check that logger has handlers
        assert len(logger.handlers) == 2
        
        # Check that logger level is DEBUG
        assert logger.level == logging.DEBUG
        
        # Test logging works
        logger.info('Test message')
        
        # Verify file was created and has content
        assert os.path.exists(log_file)
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'Test message' in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_filters_binary_data():
    """Test that logger filters out binary data"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info(b'binary data')
        
        # File should be empty or not contain binary data
        with open(log_file, 'r') as f:
            content = f.read()
        assert b'binary data'.decode() not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
