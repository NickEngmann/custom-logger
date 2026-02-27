import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


def test_binary_filter_blocks_bytes():
    """Test that BinaryFilter blocks bytes messages."""
    filter_obj = BinaryFilter()
    
    # Create a mock log record with bytes message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=b"binary data",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) is False


def test_binary_filter_blocks_stream_messages():
    """Test that BinaryFilter blocks messages containing STREAM."""
    filter_obj = BinaryFilter()
    
    # Create a mock log record with STREAM in message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a STREAM message",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) is False


def test_binary_filter_allows_text_messages():
    """Test that BinaryFilter allows normal text messages."""
    filter_obj = BinaryFilter()
    
    # Create a mock log record with normal text message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a normal message",
        args=(),
        exc_info=None
    )
    
    assert filter_obj.filter(record) is True


def test_get_logger_creates_logger():
    """Test that get_logger returns a valid logger."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
        log_file = tmp.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        assert isinstance(logger, logging.Logger)
        assert logger.level == logging.DEBUG
        
        # Test that logger can log messages
        logger.info("Test message")
        
        # Verify log file was created
        assert os.path.exists(log_file)
        
        with open(log_file, 'r') as f:
            content = f.read()
            assert "Test message" in content
            assert "https://github.com/test/repo" in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)


def test_get_logger_filters_binary_data():
    """Test that logger filters out binary data."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
        log_file = tmp.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        logger.info(b"binary data")
        
        # Binary data should not be in the log file
        with open(log_file, 'r') as f:
            content = f.read()
            assert "binary data" not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)


def test_get_logger_filters_stream_messages():
    """Test that logger filters out messages containing STREAM."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
        log_file = tmp.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        logger.info("This is a STREAM message")
        
        # STREAM messages should not be in the log file
        with open(log_file, 'r') as f:
            content = f.read()
            assert "STREAM" not in content
    finally:
        if os.path.exists(log_file):
            os.unlink(log_file)
