# test_custom_logger.py
import logging
import os
import tempfile
import pytest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a text message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"\x00\x01\x02 binary data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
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

    def test_filter_allows_messages_with_stream_substring(self):
        """Test that messages with 'STREAM' as part of another word are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a STREAMING message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_messages_without_stream(self):
        """Test that messages without 'STREAM' are allowed."""
        filter_obj = BinaryFilter()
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


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
            tmp_file_path = tmp_file.name
        try:
            logger = get_logger(tmp_file_path, "https://github.com/test/repo")
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the logger format includes the repo URL."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
            tmp_file_path = tmp_file.name
        try:
            repo_url = "https://github.com/test/repo"
            logger = get_logger(tmp_file_path, repo_url)
            
            # Get the formatter from the file handler
            # We need to find the handler that has our custom formatter with repo_url
            found = False
            for handler in logger.handlers:
                formatter = handler.formatter
                if formatter is not None and hasattr(formatter, '_fmt'):
                    # Check that the format string contains the repo URL
                    if repo_url in formatter._fmt:
                        found = True
                        break
            
            assert found, f"Repo URL not found in any handler formatter"
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    def test_get_logger_creates_log_file(self):
        """Test that get_logger creates the log file."""
            # Create a temporary file path
        temp_dir = tempfile.mkdtemp()
        log_file_path = os.path.join(temp_dir, "test.log")
        
        try:
            logger = get_logger(log_file_path, "https://github.com/test/repo")
            
            # Log a message
            logger.info("Test message")
            
            # Check that the log file was created
            assert os.path.exists(log_file_path)
        finally:
            # Clean up
            if os.path.exists(log_file_path):
                os.unlink(log_file_path)
            os.rmdir(temp_dir)

    def test_get_logger_handles_binary_data(self):
        """Test that binary data is filtered out by the logger."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
            tmp_file_path = tmp_file.name
        try:
            logger = get_logger(tmp_file_path, "https://github.com/test/repo")
            
            # Log binary data
            logger.info(b"\x00\x01\x02 binary data")
            
            # Check that the log file is empty (binary data should be filtered)
            with open(tmp_file_path, 'r') as f:
                content = f.read()
            assert content == ""
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    def test_get_logger_logs_text_data(self):
        """Test that text data is logged properly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
            tmp_file_path = tmp_file.name
        try:
            logger = get_logger(tmp_file_path, "https://github.com/test/repo")
            
            # Log text data
            logger.info("Test message")
            
            # Check that the log file contains the message
            with open(tmp_file_path, 'r') as f:
                content = f.read()
            assert "Test message" in content
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    def test_get_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp_file:
            tmp_file_path = tmp_file.name
        try:
            logger = get_logger(tmp_file_path, "https://github.com/test/repo")
            
            # Log a STREAM message
            logger.info("This is a STREAM message")
            
            # Check that the log file is empty (STREAM messages should be filtered)
            with open(tmp_file_path, 'r') as f:
                content = f.read()
            assert content == ""
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
