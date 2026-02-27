# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test that BinaryFilter rejects bytes messages"""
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

def test_binary_filter_with_string():
    """Test that BinaryFilter accepts string messages"""
    filter = BinaryFilter()
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='normal message',
        args=(),
        exc_info=None
    )
    assert filter.filter(record) == True

def test_binary_filter_with_stream():
    """Test that BinaryFilter rejects messages containing STREAM"""
    filter = BinaryFilter()
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='STREAM data',
        args=(),
        exc_info=None
    )
    assert filter.filter(record) == False

def test_get_logger_creates_logger():
    """Test that get_logger returns a logger instance"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        assert isinstance(logger, logging.Logger)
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

def test_logger_handles_binary_message():
    """Test that logger skips binary messages"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info(b'binary message')
        
        # Binary message should not be in the log
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'binary message' not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_handles_stream_message():
    """Test that logger skips messages containing STREAM"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info('STREAM data')
        
        # STREAM message should not be in the log
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'STREAM' not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
