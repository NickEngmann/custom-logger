# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test that BinaryFilter properly handles bytes messages"""
    filter = BinaryFilter()
    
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
    
    # Should return False to skip binary data
    assert filter.filter(record) == False

def test_binary_filter_with_text():
    """Test that BinaryFilter allows text messages"""
    filter = BinaryFilter()
    
    # Create a log record with text message
    record = logging.LogRecord(
        name='test',
        level=logging.INFO,
        pathname='',
        lineno=0,
        msg='This is a text message',
        args=(),
        exc_info=None
    )
    
    # Should return True to allow text data
    assert filter.filter(record) == True

def test_binary_filter_with_stream_text():
    """Test that BinaryFilter skips messages containing STREAM"""
    filter = BinaryFilter()
    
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
    
    # Should return False to skip STREAM messages
    assert filter.filter(record) == False

def test_get_logger_creates_logger():
    """Test that get_logger returns a logger with expected handlers"""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, 'test.log')
        repo_url = 'https://test.repo.url'
        
        logger = get_logger(log_file, repo_url)
        
        # Check that logger is a logging.Logger instance
        assert isinstance(logger, logging.Logger)
        
        # Check that logger has handlers
        assert len(logger.handlers) >= 2  # file and console handlers

def test_get_logger_file_handler():
    """Test that get_logger creates a file handler"""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, 'test.log')
        repo_url = 'https://test.repo.url'
        
        logger = get_logger(log_file, repo_url)
        
        # Check that file handler exists
        file_handler_exists = any(
            isinstance(h, logging.FileHandler) for h in logger.handlers
        )
        assert file_handler_exists == True

def test_logger_writes_to_file():
    """Test that logger actually writes to the log file"""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, 'test.log')
        repo_url = 'https://test.repo.url'
        
        logger = get_logger(log_file, repo_url)
        logger.info('Test message')
        
        # Check that file was created and contains the message
        assert os.path.exists(log_file)
        with open(log_file, 'r') as f:
            content = f.read()
            assert 'Test message' in content
            assert 'https://test.repo.url' in content

def test_logger_handles_bytes_message():
    """Test that logger properly handles bytes messages without crashing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, 'test.log')
        repo_url = 'https://test.repo.url'
        
        logger = get_logger(log_file, repo_url)
        
        # This should not crash even though bytes messages are filtered
        logger.info(b'binary data')
        
        # File should still exist but may be empty or not contain binary data
        assert os.path.exists(log_file)

def test_logger_handles_stream_message():
    """Test that logger properly handles STREAM messages"""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, 'test.log')
        repo_url = 'https://test.repo.url'
        
        logger = get_logger(log_file, repo_url)
        logger.info('This is a STREAM message')
        
        # File should exist
        assert os.path.exists(log_file)
        with open(log_file, 'r') as f:
            content = f.read()
            # STREAM messages should be filtered from file
            assert 'STREAM' not in content
