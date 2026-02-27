# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter


def test_binary_filter_allows_text():
    """Test that BinaryFilter allows text messages through"""
    filter_obj = BinaryFilter()
    
    # Create a log record with text message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='This is a test message',
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == True


def test_binary_filter_blocks_bytes():
    """Test that BinaryFilter blocks binary messages"""
    filter_obj = BinaryFilter()
    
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
    
    assert filter_obj.filter(record) == False


def test_binary_filter_blocks_stream():
    """Test that BinaryFilter blocks messages containing STREAM"""
    filter_obj = BinaryFilter()
    
    # Create a log record with STREAM in message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='This is a STREAM message',
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == False


def test_get_logger_creates_logger():
    """Test that get_logger returns a logger instance"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        assert isinstance(logger, logging.Logger)
    finally:
        os.unlink(log_file)


def test_logger_writes_to_file():
    """Test that logger writes messages to the log file"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        logger.info('Test message')
        
        # Read the log file
        with open(log_file, 'r') as f:
            content = f.read()
        
        assert 'Test message' in content
        assert 'https://test.repo.url' in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)


def test_logger_handles_bytes_correctly():
    """Test that logger handles binary data correctly (doesn't crash)"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        # This should not crash and should not write binary data
        logger.info(b'\x00\x01\x02')
        
        # Read the log file - should be empty or not contain the binary data
        with open(log_file, 'r') as f:
            content = f.read()
        
        # Binary data should be filtered out
        assert b'\x00\x01\x02'.decode('utf-8', errors='ignore') not in content or len(content) == 0
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)


def test_logger_handles_stream_messages():
    """Test that logger handles STREAM messages correctly"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        log_file = f.name
    
    try:
        logger = get_logger(log_file, 'https://test.repo.url')
        # This should not crash and should not write STREAM data to console
        logger.info('This is a STREAM message')
        
        # Read the log file - should be empty or not contain the STREAM message
        with open(log_file, 'r') as f:
            content = f.read()
        
        # STREAM messages should be filtered out
        assert 'STREAM' not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
