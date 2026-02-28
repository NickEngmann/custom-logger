# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


def test_binary_filter_filters_bytes():
    """Test that BinaryFilter filters out bytes messages."""
    filter = BinaryFilter()
    
    # Create a log record with bytes message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=b"binary data",
        args=(),
        exc_info=None
    )
    
    # Filter should return False for bytes (meaning it will be filtered out)
    assert filter.filter(record) == False


def test_binary_filter_allows_strings():
    """Test that BinaryFilter allows string messages through."""
    filter = BinaryFilter()
    
    # Create a log record with string message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="string message",
        args=(),
        exc_info=None
    )
    
    # Filter should return True for strings (meaning it will be logged)
    assert filter.filter(record) == True


def test_binary_filter_filters_stream_messages():
    """Test that BinaryFilter filters out messages containing 'STREAM'."""
    filter = BinaryFilter()
    
    # Create a log record with STREAM in message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a STREAM message",
        args=(),
        exc_info=None
    )
    
    # Filter should return False for STREAM messages
    assert filter.filter(record) == False


def test_binary_filter_allows_non_stream_strings():
    """Test that BinaryFilter allows normal string messages through."""
    filter = BinaryFilter()
    
    # Create a log record with normal string message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a normal message",
        args=(),
        exc_info=None
    )
    
    # Filter should return True for normal messages
    assert filter.filter(record) == True


def test_get_logger_returns_logger():
    """Test that get_logger returns a logger instance."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test.log")
        logger = get_logger(log_file, "https://github.com/test/repo")
        assert isinstance(logger, logging.Logger)


def test_get_logger_has_file_handler():
    """Test that get_logger adds a file handler."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test.log")
        logger = get_logger(log_file, "https://github.com/test/repo")
        
        # Check that logger has handlers
        assert len(logger.handlers) >= 1
        
        # Check that at least one handler is a FileHandler
        has_file_handler = any(isinstance(h, logging.FileHandler) for h in logger.handlers)
        assert has_file_handler == True


def test_get_logger_has_console_handler():
    """Test that get_logger adds a console handler."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test.log")
        logger = get_logger(log_file, "https://github.com/test/repo")
        
        # Check that logger has handlers
        assert len(logger.handlers) >= 1
        
        # Check that at least one handler is a StreamHandler (console)
        has_console_handler = any(isinstance(h, logging.StreamHandler) for h in logger.handlers)
        assert has_console_handler == True


def test_logger_filters_binary_data():
    """Test that the logger actually filters out binary data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test_binary.log")
        logger = get_logger(log_file, "https://github.com/test/repo")
        
        # Log a binary message
        logger.info(b"binary data here")
        
        # Log a string message
        logger.info("string message here")
        
        # Read the log file
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                content = f.read()
            # Binary message should not be in the log
            assert b"binary data" not in content.encode()


def test_logger_filters_stream_messages():
    """Test that the logger filters out messages containing 'STREAM'."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = os.path.join(tmpdir, "test_stream.log")
        logger = get_logger(log_file, "https://github.com/test/repo")
        
        # Log a STREAM message
        logger.info("This is a STREAM message")
        
        # Log a normal message
        logger.info("This is a normal message")
        
        # Read the log file
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                content = f.read()
            # STREAM message should not be in the log
            assert "STREAM" not in content
            # Normal message should be in the log
            assert "normal message" in content
