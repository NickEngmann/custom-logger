# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_blocks_bytes_message(self):
        """Test that BinaryFilter blocks messages that are bytes."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"binary data here",
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        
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

    def test_filter_allows_text_messages(self):
        """Test that BinaryFilter allows normal text messages."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a normal text message",
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True

    def test_filter_allows_text_with_stream_substring(self):
        """Test that BinaryFilter allows text where 'STREAM' is part of another word."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a streamable message",
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True

    def test_filter_allows_empty_message(self):
        """Test that BinaryFilter allows empty string messages."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="",
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_has_file_handler(self):
        """Test that get_logger adds a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            assert len(logger.handlers) >= 1
            
            has_file_handler = any(isinstance(h, logging.FileHandler) for h in logger.handlers)
            assert has_file_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console/stream handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            
            has_console_handler = any(isinstance(h, logging.StreamHandler) for h in logger.handlers)
            assert has_console_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    formatter = handler.formatter
                    assert formatter is not None
                    assert repo_url in formatter._fmt
                    break
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_get_logger_sets_debug_level(self):
        """Test that get_logger sets the log level to DEBUG."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_writes_to_file(self):
        """Test that the logger actually writes to the log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("Test message")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "Test message" in content
            assert "https://github.com/test/repo" in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_filters_binary_data(self):
        """Test that the logger filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info(b"binary data")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert b"binary data".decode() not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, "https://github.com/test/repo")
            logger.info("This is a STREAM message")
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert "STREAM" not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
