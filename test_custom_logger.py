# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test that BinaryFilter properly handles bytes messages"""
    filter_obj = BinaryFilter()
    
    # Create a log record with bytes message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg=b'binary data',
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == False, "Should filter out bytes messages"

def test_binary_filter_with_text():
    """Test that BinaryFilter allows text messages through"""
    filter_obj = BinaryFilter()
    
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='text message',
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == True, "Should allow text messages"

def test_binary_filter_with_stream():
    """Test that BinaryFilter filters out STREAM messages"""
    filter_obj = BinaryFilter()
    
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='STREAM: some data',
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == False, "Should filter out STREAM messages"

def test_get_logger_creates_logger():
    """Test that get_logger returns a proper logger instance"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        assert isinstance(logger, logging.Logger), "Should return a Logger instance"
        assert logger.level == logging.DEBUG, "Logger level should be DEBUG"
        assert len(logger.handlers) == 2, "Should have 2 handlers (file and console)"
    finally:
        os.unlink(log_file)

def test_logger_writes_to_file():
    """Test that logger actually writes messages to the log file"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info('Test message')
        logger.debug('Debug message')
        
        # Read the log file
        with open(log_file, 'r') as f:
            content = f.read()
        
        assert 'Test message' in content, "Log file should contain the info message"
        assert 'DEBUG' in content, "Log file should contain debug level"
        assert 'https://test.repo.url' in content, "Log file should contain repo URL"
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_handles_binary_data():
    """Test that logger properly handles binary data without crashing"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        # This should not crash even though binary data is filtered
        logger.info(b'binary data')
        logger.info('normal message')
        
        with open(log_file, 'r') as f:
            content = f.read()
        
        # Binary data should not be in the log
        assert 'binary data' not in content, "Binary data should be filtered out"
        assert 'normal message' in content, "Normal message should be logged"
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
