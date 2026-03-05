import pytest
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter


def test_get_logger_returns_logger():
    """Test that get_logger returns a logger instance."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp_path = tmp.name
    try:
        logger = get_logger(tmp_path, "https://example.com")
        assert isinstance(logger, logging.Logger)
        assert logger.name == "custom_logger"
    finally:
        os.unlink(tmp_path)


def test_logger_creates_log_file():
    """Test that logger creates a log file."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp_path = tmp.name
    try:
        os.unlink(tmp_path)
        logger = get_logger(tmp_path, "https://example.com")
        logger.info("Test message")
        assert os.path.exists(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def test_logger_formats_message_with_repo_url():
    """Test that log messages include the repo URL."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp_path = tmp.name
    try:
        repo_url = "https://github.com/test/repo"
        logger = get_logger(tmp_path, repo_url)
        logger.info("Test message")
        
        with open(tmp_path, 'r') as f:
            content = f.read()
        assert repo_url in content
        assert "Test message" in content
    finally:
        os.unlink(tmp_path)


def test_binary_filter():
    """Test that BinaryFilter correctly identifies binary data."""
    filter_obj = BinaryFilter()
    
    # Test with bytes
    record_bytes = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="test.py",
        lineno=1,
        msg=b"binary data",
        args=(),
        exc_info=None
    )
    assert filter_obj.filter(record_bytes) == False
    
    # Test with string
    record_str = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="test.py",
        lineno=1,
        msg="string message",
        args=(),
        exc_info=None
    )
    assert filter_obj.filter(record_str) == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
