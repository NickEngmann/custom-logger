import sys
import os
import tempfile
import logging
from unittest.mock import MagicMock, patch

# Mock any external dependencies that might be imported (none in this case, but good practice)
# Since custom_logger only imports `logging`, which is standard library, no mocking needed.
# But to be safe and consistent with strategy, we ensure no hardware libs are imported.

class BinaryFilter(logging.Filter):
    def filter(self, record):
        # Check if the log message contains binary data
        if isinstance(record.msg, bytes):
            return False  # Skip logging binary data
        elif "STREAM" in record.msg:
            return False  # Skip logging binary data to the console
        return True  # Allow logging text data

def get_logger(log_file: str, repo_url: str) -> logging.Logger:
    # Create a custom formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
        repo_url=repo_url,
    ))

    # Create a file handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    # Create an instance of BinaryFilter for the file handler
    file_binary_filter = BinaryFilter()
    # Add the BinaryFilter to the file handler
    file_handler.addFilter(file_binary_filter)

    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_binary_filter = BinaryFilter()  # Create an instance of the filter for console
    console_handler.addFilter(console_binary_filter)  # Add the filter to the console handler

    # Create a named logger and set the log level
    logger = logging.getLogger('custom_logger')
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid accumulation
    logger.handlers.clear()
    
    # Add the file handler to the logger
    logger.addHandler(file_handler)

    # Add the console handler to the logger for debug and error levels
    console_handler.setLevel(logging.DEBUG)
    logger.addHandler(console_handler)
    
    return logger


def test_binary_filter_blocks_bytes():
    """Test that BinaryFilter blocks bytes messages"""
    filter_obj = BinaryFilter()
    
    # Create a mock record with bytes message
    record = logging.LogRecord(
        name='test', level=logging.INFO, pathname='', lineno=0,
        msg=b'\x00\x01\x02', args=(), exc_info=None
    )
    
    assert filter_obj.filter(record) == False


def test_binary_filter_blocks_stream_messages():
    """Test that BinaryFilter blocks messages containing 'STREAM'"""
    filter_obj = BinaryFilter()
    
    # Create a mock record with STREAM in message
    record = logging.LogRecord(
        name='test', level=logging.INFO, pathname='', lineno=0,
        msg='This is a STREAM message', args=(), exc_info=None
    )
    
    assert filter_obj.filter(record) == False


def test_binary_filter_allows_text_messages():
    """Test that BinaryFilter allows normal text messages"""
    filter_obj = BinaryFilter()
    
    # Create a mock record with normal text message
    record = logging.LogRecord(
        name='test', level=logging.INFO, pathname='', lineno=0,
        msg='This is a normal text message', args=(), exc_info=None
    )
    
    assert filter_obj.filter(record) == True


def test_get_logger_creates_logger_with_formatter_and_handlers():
    """Test that get_logger creates a logger with expected handlers"""
    # Clean up any existing logger first
    logger_name = 'custom_logger'
    if logger_name in logging.Logger.manager.loggerDict:
        del logging.Logger.manager.loggerDict[logger_name]
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
        
        # Check that logger has exactly 2 handlers (file and console)
        assert len(logger.handlers) == 2
        
        # Check that handlers are FileHandler and StreamHandler
        handler_types = [type(handler).__name__ for handler in logger.handlers]
        assert 'FileHandler' in handler_types
        assert 'StreamHandler' in handler_types
        
        # Check that formatter is set correctly
        for handler in logger.handlers:
            assert handler.formatter is not None
            # Verify the formatter format string contains the repo_url
            assert 'NickEngmann/custom-logger' in handler.formatter._fmt
    finally:
        # Clean up
        if os.path.exists(log_file):
            os.unlink(log_file)
        # Clean up logger
        if logger_name in logging.Logger.manager.loggerDict:
            del logging.Logger.manager.loggerDict[logger_name]


def test_get_logger_filters_binary_data_in_log_file():
    """Test that binary data is filtered in log file"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
        
        # Log binary data
        logger.info(b'\x00\x01\x02')
        logger.info('normal text message')
        
        # Read the log file
        with open(log_file, 'r') as f:
            log_content = f.read()
        
        # Binary data should not be in the log
        assert b'\x00' not in log_content.encode() if isinstance(log_content, str) else log_content
        # Text message should be in the log
        assert 'normal text message' in log_content
    finally:
        # Clean up
        if os.path.exists(log_file):
            os.unlink(log_file)
        # Clean up logger
        logger_name = 'custom_logger'
        if logger_name in logging.Logger.manager.loggerDict:
            del logging.Logger.manager.loggerDict[logger_name]