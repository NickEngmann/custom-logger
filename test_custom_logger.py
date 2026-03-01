# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger

def test_binary_filter_blocks_binary_data():
    """Test that BinaryFilter blocks binary data."""
    filter_obj = BinaryFilter()
    
    # Create a log record with binary message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=b"binary data",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == False

def test_binary_filter_blocks_stream_messages():
    """Test that BinaryFilter blocks messages containing 'STREAM'."""
    filter_obj = BinaryFilter()
    
    # Create a log record with STREAM in message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is STREAM data",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == False

def test_binary_filter_allows_text_messages():
    """Test that BinaryFilter allows normal text messages."""
    filter_obj = BinaryFilter()
    
    # Create a log record with normal text message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a normal text message",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) == True

def test_get_logger_returns_logger():
    """Test that get_logger returns a logger instance."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        assert isinstance(logger, logging.Logger)
        assert logger.level == logging.DEBUG
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_writes_to_file():
    """Test that the logger writes messages to the log file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        logger.info("Test message")
        logger.removeHandler(logger.handlers[0])  # Remove file handler
        logger.removeHandler(logger.handlers[0])  # Remove console handler
        
        with open(log_file, 'r') as f:
            content = f.read()
        
        assert "Test message" in content
        assert "https://github.com/test/repo" in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_filters_binary_data_from_file():
    """Test that binary data is filtered from file logs."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        logger.info(b"Binary data")
        logger.info("Normal text")
        logger.removeHandler(logger.handlers[0])  # Remove file handler
        logger.removeHandler(logger.handlers[1])  # Remove console handler
        
        with open(log_file, 'r') as f:
            content = f.read()
        
        # Binary data should not be in the file
        assert b"Binary data".decode() not in content
        # Normal text should be in the file
        assert "Normal text" in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)

def test_logger_filters_stream_messages():
    """Test that STREAM messages are filtered from logs."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        logger.info("This is STREAM data")
        logger.info("Normal text")
        logger.removeHandler(logger.handlers[0])  # Remove file handler
        logger.removeHandler(logger.handlers[1])  # Remove console handler
        
        with open(log_file, 'r') as f:
            content = f.read()
        
        # STREAM message should not be in the file
        assert "STREAM" not in content
        # Normal text should be in the file
        assert "Normal text" in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
