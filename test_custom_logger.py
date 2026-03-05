import pytest
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    def test_filter_bytes(self):
        """Test that binary data is filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg=b"binary_data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_stream_string(self):
        """Test that STREAM strings are filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="STREAM binary data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_text(self):
        """Test that text data is allowed"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="normal log message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    def test_logger_creation(self):
        """Test that logger is created with correct name"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = get_logger(tmp_path, "https://github.com/test/repo")
            assert logger.name == "custom_logger"
            assert len(logger.handlers) == 2
        finally:
            os.unlink(tmp_path)

    def test_logger_with_custom_name(self):
        """Test logger with custom name"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = get_logger(tmp_path, "https://github.com/test/repo", name="my_logger")
            assert logger.name == "my_logger"
        finally:
            os.unlink(tmp_path)

    def test_logger_format_includes_repo_url(self):
        """Test that log format includes repo URL"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = get_logger(tmp_path, "https://github.com/test/repo")
            record = logging.LogRecord(
                name="test",
                level=logging.INFO,
                pathname="test.py",
                lineno=1,
                msg="test message",
                args=(),
                exc_info=None
            )
            formatted = logger.handlers[0].formatter.format(record)
            assert "https://github.com/test/repo" in formatted
        finally:
            os.unlink(tmp_path)

    def test_logger_filters_binary_data(self):
        """Test that binary data is filtered from logs"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = get_logger(tmp_path, "https://github.com/test/repo")
            
            # Log binary data - should be filtered
            logger.info(b"binary_data")
            
            # Log text data - should be logged
            logger.info("normal message")
            
            # Read log file and verify binary data is not present
            with open(tmp_path, 'r') as f:
                log_content = f.read()
            
            assert b"binary_data" not in log_content.encode()
            assert "normal message" in log_content
        finally:
            os.unlink(tmp_path)
