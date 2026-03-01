# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger

def test_binary_filter_allows_text_messages():
    """Test that BinaryFilter allows text messages through."""
    filter = BinaryFilter()
    
    # Create a log record with a text message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='This is a test message',
        args=(),
        exc_info=None
    )
    
    assert filter.filter(record) == True

def test_binary_filter_blocks_bytes_messages():
    """Test that BinaryFilter blocks bytes messages."""
    filter = BinaryFilter()
    
    # Create a log record with bytes message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg=b'\x00\x01\x02',
        args=(),
        exc_info=None
    )
    
    assert filter.filter(record) == False

def test_binary_filter_blocks_stream_messages():
    """Test that BinaryFilter blocks messages containing 'STREAM'."""
    filter = BinaryFilter()
    
    # Create a log record with a message containing STREAM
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

def test_get_logger_creates_logger():
    """Test that get_logger returns a valid logger."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'test-repo-url')
        
        assert logger is not None
        assert isinstance(logger, logging.Logger)
        assert logger.level == logging.DEBUG
        
        # Test that the logger can log messages
        logger.info('Test message')
        
        # Verify log file was created
        assert os.path.exists(log_file)
        
        with open(log_file, 'r') as f:
            content = f.read()
            assert 'Test message' in content
            assert 'test-repo-url' in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_get_logger_with_binary_message():
    """Test that binary messages are not written to log file."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'test-repo-url')
        
        # Log a normal message
        logger.info('Normal message')
        
        # Log a binary message (should be filtered out)
        logger.info(b'\x00\x01\x02')
        
        # Log a STREAM message (should be filtered out)
        logger.info('STREAM data')
        
        with open(log_file, 'r') as f:
            content = f.read()
            assert 'Normal message' in content
            # Binary and STREAM messages should not be in the log
            assert b'\x00\x01\x02'.decode() not in content
            assert 'STREAM data' not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
