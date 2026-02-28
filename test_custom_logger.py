# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test that BinaryFilter filters out bytes messages"""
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
    assert filter.filter(record) == True

def test_get_logger_creates_logger():
    """Test that get_logger returns a logger instance"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        assert isinstance(logger, logging.Logger)
        assert logger.level == logging.DEBUG
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_writes_to_file():
    """Test that logger writes messages to the file"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info('Test message')
        
        # Give time for file to be written
        logger.handlers[0].flush()
        
        with open(log_file, 'r') as f:
            content = f.read()
        assert 'Test message' in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_handles_binary_message():
    """Test that logger properly handles binary messages"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        # Binary messages should be filtered out
        logger.info(b'binary message')
        
        # Give time for file to be written
        logger.handlers[0].flush()
        
        with open(log_file, 'r') as f:
            content = f.read()
        # Binary message should not be in the file
        assert 'binary' not in content.lower() or len(content) == 0
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
