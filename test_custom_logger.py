# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


def test_binary_filter_blocks_bytes():
    """Test that BinaryFilter blocks bytes messages."""
    filter_obj = BinaryFilter()
    
    # Create a log record with bytes message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=b"binary data here",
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
        msg="This is a STREAM message",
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


def test_get_logger_creates_logger():
    """Test that get_logger returns a logger instance."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
        log_file = tmp_file.name
    
    try:
        logger = get_logger(log_file, "https://github.com/test/repo")
        assert isinstance(logger, logging.Logger)
        assert logger.level == logging.DEBUG
    finally:
        os.unlink(log_file)


def test_get_logger_includes_repo_url_in_format():
    """Test that the log format includes the repo URL."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
        log_file = tmp_file.name
    
    try:
        repo_url = "https://github.com/test/repo"
        logger = get_logger(log_file, repo_url)
        
        # Log a test message
        logger.info("Format test")
        
        # Read the log file and check that it contains the repo URL
        with open(log_file, 'r') as f:
            content = f.read()
        
        assert repo_url in content
    finally:
        os.unlink(log_file)


def test_logger_writes_to_file(tmp_path):
    """Test that the logger writes messages to the log file."""
    log_file = tmp_path / "test.log"
    repo_url = "https://github.com/test/repo"
    
    logger = get_logger(str(log_file), repo_url)
    
    # Log a message
    logger.info("Test message")
    
    # Check that the message was written to the file
    assert log_file.exists()
    content = log_file.read_text()
    assert "Test message" in content
    assert repo_url in content


def test_logger_filters_binary_data_to_file(tmp_path):
    """Test that binary data is filtered out and not written to file."""
    log_file = tmp_path / "test.log"
    repo_url = "https://github.com/test/repo"
    
    logger = get_logger(str(log_file), repo_url)
    
    # Try to log binary data
    logger.info(b"binary data")
    
    # Check that the file was created but doesn't contain binary data
    assert log_file.exists()
    content = log_file.read_text()
    assert "binary data" not in content


def test_logger_filters_stream_messages(tmp_path):
    """Test that messages containing 'STREAM' are filtered out."""
    log_file = tmp_path / "test.log"
    repo_url = "https://github.com/test/repo"
    
    logger = get_logger(str(log_file), repo_url)
    
    # Log a message with STREAM
    logger.info("This is a STREAM message")
    
    # Check that the file was created but doesn't contain STREAM message
    assert log_file.exists()
    content = log_file.read_text()
    assert "STREAM" not in content
