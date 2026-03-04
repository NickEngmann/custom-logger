import pytest
import logging
import os
import tempfile
import sys

# Add the parent directory to the path so we can import custom_logger
sys.path.insert(0, '')

from custom_logger import get_logger, BinaryFilter


class TestBinaryFilter:
    def test_filter_bytes(self):
        """Test that binary data is filtered out"""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg=b"binary data",
            args=(),
            exc_info=None
        )
        assert BinaryFilter().filter(record) is False

    def test_filter_text(self):
        """Test that text data is allowed through"""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="hello world",
            args=(),
            exc_info=None
        )
        assert BinaryFilter().filter(record) is True


class TestGetLogger:
    def test_logger_creation(self):
        """Test that logger can be created"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://example.com")
            assert logger is not None
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(log_file):
                os.remove(log_file)

    def test_logger_output(self):
        """Test that logger produces output"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://example.com")
            logger.info("test message")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "test message" in content
            assert "https://example.com" in content
        finally:
            if os.path.exists(log_file):
                os.remove(log_file)
